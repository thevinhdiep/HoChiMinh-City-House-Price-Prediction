# VinhCrawler v1.0 — Base Spider
# Lớp trừu tượng chuẩn cho mọi Spider (Refactor hoàn toàn)
from abc import ABC, abstractmethod
from scraper.engine.rate_limiter import RateLimiter
from scraper.engine.retry_manager import RetryManager
from scraper.pipeline.date_filter import DateFilter
from scraper.pipeline.dedup_filter import DedupFilter
from scraper.pipeline.checkpoint import CheckpointManager
from scraper.storage.db_writer import DBWriter
from scraper.storage.csv_writer import CSVWriter
from scraper.storage.logger import create_logger


class BaseSpider(ABC):
    """
    Lớp cha chuẩn cho mọi Spider trong hệ thống VinhCrawler.
    Mỗi Spider kế thừa sẽ được tự động trang bị đầy đủ:
    - Logger (ghi log)
    - RateLimiter (kiểm soát tốc độ)
    - RetryManager (thử lại thông minh)
    - DateFilter (lọc theo thời gian)
    - DedupFilter (lọc trùng)
    - CheckpointManager (lưu vị trí dở)
    - DBWriter (ghi PostgreSQL)
    - CSVWriter (backup CSV)
    """

    def __init__(self, name):
        self.name = name
        self.logger = create_logger(name)
        self.rate_limiter = RateLimiter(spider_name=name, logger=self.logger)
        self.retry_manager = RetryManager(logger=self.logger)
        self.date_filter = DateFilter(logger=self.logger)
        self.dedup_filter = DedupFilter(logger=self.logger)
        self.checkpoint = CheckpointManager()
        self.db_writer = DBWriter(logger=self.logger)
        self.csv_writer = CSVWriter(spider_name=name)
        self._total_saved = 0

    def process_item(self, listing):
        """
        Pipeline xử lý 1 tin đăng:
        1. Kiểm tra trùng lặp (Dedup)
        2. Kiểm tra ngày đăng (DateFilter)
        3. Ghi vào DB + CSV
        
        Args:
            listing: dict chứa dữ liệu tin đăng
            
        Returns:
            bool: True nếu tin được lưu thành công, False nếu bị lọc
        """
        sid = listing.get("source_listing_id", "")

        # Tầng 1: Lọc trùng trong bộ nhớ
        if self.dedup_filter.is_duplicate(sid):
            return False

        # Tầng 2: Lọc theo ngày đăng
        posted_date = listing.get("posted_date")
        if not self.date_filter.check(posted_date):
            self.logger.debug(f"Bỏ qua tin cũ: {sid} (ngày: {posted_date})")
            return False

        # Qua hết bộ lọc → Ghi vào DB + CSV
        self.db_writer.add(listing)
        self.csv_writer.write(listing)
        self._total_saved += 1

        self.logger.info(f"✅ [{self._total_saved}] Đã lưu: {listing.get('title', '')[:50]}")
        return True

    def save_checkpoint(self, district, page):
        """Lưu checkpoint sau mỗi batch"""
        self.checkpoint.update_spider(
            spider_name=self.name,
            district=district,
            page=page,
            total_saved=self._total_saved,
        )

    def finish(self):
        """Kết thúc phiên cào: flush buffer + đóng kết nối + in thống kê"""
        self.db_writer.close()
        self.csv_writer.close()

        self.logger.info("=" * 50)
        self.logger.info(f"🏁 [{self.name}] KẾT THÚC PHIÊN CÀO")
        self.logger.info(f"   Tổng tin lưu: {self._total_saved}")
        self.logger.info(f"   Tin trùng bỏ qua: {self.dedup_filter.get_stats()['duplicates']}")
        self.logger.info(f"   Tin quá cũ bỏ qua: {self.date_filter.get_stats()['filtered']}")
        self.logger.info(f"   File CSV: {self.csv_writer.filepath}")
        self.logger.info("=" * 50)

    @abstractmethod
    def scrape(self, num_pages=50, resume=False):
        """
        [BẮT BUỘC] Mỗi spider con phải tự viết hàm này.
        Logic bóc tách HTML đặc thù của từng trang web.
        """
        pass
