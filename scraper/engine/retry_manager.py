# =============================================================
# VinhCrawler v1.0 — Retry Manager
# Hệ thống thử lại thông minh với Exponential Backoff
# Lấy cảm hứng từ Crawlee RequestQueue nhưng tự build 100%
# =============================================================
import time
from scraper.config import MAX_RETRIES, RETRY_BACKOFF


class RetryManager:
    """
    Quản lý việc retry request khi gặp lỗi.
    Sử dụng Exponential Backoff: 2s → 4s → 8s
    """

    def __init__(self, logger=None):
        self.logger = logger
        self.stats = {"total_retries": 0, "total_failures": 0}

    def execute_with_retry(self, func, *args, **kwargs):
        """
        Thực thi một hàm với cơ chế retry tự động.
        
        Args:
            func: Hàm cần thực thi
            *args, **kwargs: Tham số truyền vào hàm
            
        Returns:
            Kết quả của hàm hoặc None nếu thất bại
        """
        last_error = None

        for attempt in range(MAX_RETRIES):
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                last_error = e
                self.stats["total_retries"] += 1

                # Tính thời gian chờ theo Exponential Backoff
                wait_time = RETRY_BACKOFF[attempt] if attempt < len(RETRY_BACKOFF) else RETRY_BACKOFF[-1]

                msg = f"⚠️ Lần thử {attempt + 1}/{MAX_RETRIES} thất bại: {e}. Chờ {wait_time}s..."
                if self.logger:
                    self.logger.warning(msg)
                else:
                    print(msg)

                time.sleep(wait_time)

        # Sau MAX_RETRIES lần vẫn fail
        self.stats["total_failures"] += 1
        msg = f"❌ Đã thất bại sau {MAX_RETRIES} lần thử. Lỗi cuối: {last_error}"
        if self.logger:
            self.logger.error(msg)
        else:
            print(msg)

        return None

    async def execute_with_retry_async(self, func, *args, **kwargs):
        """Phiên bản async của execute_with_retry (dùng cho Playwright)"""
        import asyncio
        last_error = None

        for attempt in range(MAX_RETRIES):
            try:
                result = await func(*args, **kwargs)
                return result
            except Exception as e:
                last_error = e
                self.stats["total_retries"] += 1
                wait_time = RETRY_BACKOFF[attempt] if attempt < len(RETRY_BACKOFF) else RETRY_BACKOFF[-1]

                msg = f"⚠️ [Async] Lần thử {attempt + 1}/{MAX_RETRIES} thất bại: {e}. Chờ {wait_time}s..."
                if self.logger:
                    self.logger.warning(msg)
                else:
                    print(msg)

                await asyncio.sleep(wait_time)

        self.stats["total_failures"] += 1
        return None

    def get_stats(self):
        return self.stats
