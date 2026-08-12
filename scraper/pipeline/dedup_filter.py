# VinhCrawler v1.0 — Dedup Filter
# Bộ lọc trùng lặp 2 tầng (Memory + Database)

import psycopg2
from scraper.config import DB_CONFIG

class DedupFilter:
    """
    Lọc trùng lặp 2 tầng:
    - Tầng 1 (Nhanh): Kiểm tra source_listing_id trong Set (bộ nhớ RAM)
    - Tầng 2 (Chắc): ON CONFLICT DO NOTHING trong PostgreSQL
    
    Tầng 1 cực nhanh vì chỉ là phép lookup O(1) trong Set.
    Tầng 2 là lưới an toàn cuối cùng ở tầng Database.
    """

    def __init__(self, logger=None):
        self._seen_ids = set()
        self.logger = logger
        self.stats = {"passed": 0, "duplicates": 0}
        self._load_from_db()

    def _load_from_db(self):
        """Tải toàn bộ ID đã có trong DB lên RAM để chặn cào lại khi restart"""
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cur = conn.cursor()
            cur.execute("SELECT source_listing_id FROM raw_listings;")
            rows = cur.fetchall()
            for row in rows:
                self._seen_ids.add(row[0])
            cur.close()
            conn.close()
            msg = f"🛡️ DedupFilter: Đã nạp {len(self._seen_ids)} ID từ Database để chống trùng lặp."
            if self.logger:
                self.logger.info(msg)
            else:
                print(msg)
        except Exception as e:
            msg = f"⚠️ Lỗi khi nạp ID từ DB: {e}"
            if self.logger:
                self.logger.error(msg)
            else:
                print(msg)

    def is_duplicate(self, source_listing_id):
        """
        Kiểm tra xem tin này đã được cào chưa (trong phiên cào hiện tại).
        
        Args:
            source_listing_id: Mã định danh duy nhất (VD: "BDS-12345")
            
        Returns:
            bool: True nếu trùng, False nếu mới
        """
        if source_listing_id in self._seen_ids:
            self.stats["duplicates"] += 1
            return True

        self._seen_ids.add(source_listing_id)
        self.stats["passed"] += 1
        return False

    def get_count(self):
        """Số tin unique đã cào được"""
        return len(self._seen_ids)

    def get_stats(self):
        return self.stats
