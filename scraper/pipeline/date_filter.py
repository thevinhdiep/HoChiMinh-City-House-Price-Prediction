# VinhCrawler v1.0 — Date Filter
# Bộ lọc thời gian: chỉ giữ tin từ 01/01/2026 trở đi
import re
import datetime
from scraper.config import CUTOFF_DATE, CUTOFF_STREAK


class DateFilter:
    """
    Lọc tin đăng theo ngày. Khi phát hiện tin cũ hơn CUTOFF_DATE,
    đếm streak. Nếu streak >= CUTOFF_STREAK → báo hiệu STOP.
    """

    def __init__(self, logger=None):
        self.cutoff = datetime.date.fromisoformat(CUTOFF_DATE)
        self.old_streak = 0  # Đếm số tin liên tiếp quá cũ
        self.logger = logger
        self.stats = {"passed": 0, "filtered": 0}

    def check(self, posted_date):
        """
        Kiểm tra một tin đăng có nằm trong phạm vi thời gian không.
        
        Args:
            posted_date: datetime.date hoặc None
            
        Returns:
            bool: True nếu tin hợp lệ (giữ lại), False nếu quá cũ
        """
        if posted_date is None:
            # Không có ngày → cho qua (giả định là tin mới)
            self.old_streak = 0
            self.stats["passed"] += 1
            return True

        if posted_date >= self.cutoff:
            self.old_streak = 0
            self.stats["passed"] += 1
            return True
        else:
            self.old_streak += 1
            self.stats["filtered"] += 1
            return False

    def should_stop(self):
        """
        Kiểm tra xem đã đến lúc dừng cào quận hiện tại chưa.
        Nếu CUTOFF_STREAK tin liên tiếp đều quá cũ → STOP!
        """
        return self.old_streak >= CUTOFF_STREAK

    def reset(self):
        """Reset streak khi chuyển sang quận mới"""
        self.old_streak = 0

    def get_stats(self):
        return self.stats

    @staticmethod
    def parse_date(date_text):
        """
        Tiện ích: Chuẩn hóa các chuỗi ngày tháng rác thành datetime.date
        
        Xử lý được:
        - "Hôm nay", "Hôm qua"
        - "3 giờ trước", "15 phút trước", "2 ngày trước"
        - "25/04/2026", "25-04-2026"
        - Unix timestamp (1705600000)
        """
        if not date_text:
            return None

        date_text = str(date_text).strip().lower()
        today = datetime.date.today()

        # --- Dạng tương đối ---
        if "hôm nay" in date_text or "giờ trước" in date_text or "phút trước" in date_text:
            return today
        if "hôm qua" in date_text:
            return today - datetime.timedelta(days=1)

        # "X ngày trước"
        match = re.search(r'(\d+)\s*ngày\s*trước', date_text)
        if match:
            return today - datetime.timedelta(days=int(match.group(1)))

        # "X tuần trước"
        match = re.search(r'(\d+)\s*tuần\s*trước', date_text)
        if match:
            return today - datetime.timedelta(weeks=int(match.group(1)))

        # "X tháng trước"
        match = re.search(r'(\d+)\s*tháng\s*trước', date_text)
        if match:
            months = int(match.group(1))
            return today - datetime.timedelta(days=months * 30)

        # --- Dạng dd/mm/yyyy hoặc dd-mm-yyyy ---
        match = re.search(r'(\d{1,2})[-/](\d{1,2})[-/](\d{4})', date_text)
        if match:
            try:
                return datetime.date(
                    int(match.group(3)), int(match.group(2)), int(match.group(1))
                )
            except ValueError:
                pass

        # --- Unix timestamp (NhaTot trả về dạng này) ---
        try:
            ts = int(date_text)
            if ts > 1000000000:  # Chắc chắn là timestamp
                if ts > 1000000000000: # milliseconds
                    ts = ts / 1000
                return datetime.date.fromtimestamp(ts)
        except (ValueError, OSError, OverflowError):
            pass

        return None
