# =============================================================
# VinhCrawler v1.0 — Rate Limiter
# Bộ kiểm soát tốc độ cào dữ liệu (Anti-ban)
# =============================================================
import time
import random
from scraper.config import MIN_DELAY, MAX_DELAY, RATE_LIMIT_DELAY, MAX_CONSECUTIVE_BLOCKS


class RateLimiter:
    """
    Kiểm soát tốc độ gửi request để tránh bị ban IP.
    Tự động tăng thời gian nghỉ khi phát hiện bị block.
    """

    def __init__(self, spider_name="", logger=None):
        self.spider_name = spider_name
        self.logger = logger
        self.consecutive_blocks = 0
        self.total_requests = 0
        self.is_blocked = False

    def wait(self):
        """Nghỉ ngẫu nhiên giữa 2 request (giả lập hành vi con người)"""
        delay = random.uniform(MIN_DELAY, MAX_DELAY)
        self.total_requests += 1
        time.sleep(delay)

    def on_rate_limited(self):
        """
        Gọi khi nhận HTTP 429 hoặc bị Cloudflare chặn.
        Tăng thời gian nghỉ và đếm số lần bị block liên tiếp.
        
        Returns:
            bool: True nếu nên tiếp tục, False nếu nên dừng spider
        """
        self.consecutive_blocks += 1

        if self.consecutive_blocks >= MAX_CONSECUTIVE_BLOCKS:
            msg = f"[{self.spider_name}] 🛑 Bị block {self.consecutive_blocks} lần liên tiếp. DỪNG SPIDER!"
            if self.logger:
                self.logger.error(msg)
            else:
                print(msg)
            self.is_blocked = True
            return False

        # Tăng dần thời gian chờ mỗi lần bị block
        wait_time = RATE_LIMIT_DELAY * self.consecutive_blocks
        msg = f"[{self.spider_name}] ⏳ Bị Rate Limit! Chờ {wait_time}s (lần {self.consecutive_blocks}/{MAX_CONSECUTIVE_BLOCKS})..."
        if self.logger:
            self.logger.warning(msg)
        else:
            print(msg)

        time.sleep(wait_time)
        return True

    def on_success(self):
        """Gọi khi request thành công → reset bộ đếm block"""
        self.consecutive_blocks = 0

    def should_stop(self):
        """Kiểm tra xem spider có nên dừng không"""
        return self.is_blocked

    def get_stats(self):
        return {
            "total_requests": self.total_requests,
            "consecutive_blocks": self.consecutive_blocks,
            "is_blocked": self.is_blocked,
        }
