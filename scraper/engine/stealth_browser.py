# =============================================================
# VinhCrawler v1.0 — Stealth Browser Manager
# Quản lý vòng đời trình duyệt tàng hình (Selenium UC + Playwright)
# =============================================================
import os
import undetected_chromedriver as uc
from scraper.config import BASE_DIR


import threading
import time

_uc_lock = threading.Lock()

class SeleniumEngine:
    """
    Engine trình duyệt Selenium Undetected.
    Dùng cho: Batdongsan, Alonhadat (các trang có Cloudflare).
    Tự quản lý profile riêng biệt cho mỗi spider để tránh xung đột.
    """

    def __init__(self, profile_name=None, headless=False):
        self.driver = None
        self.headless = headless
        self.profile_dir = None
        self.profile_name = profile_name
        
        if profile_name:
            self.profile_dir = os.path.abspath(os.path.join(os.getcwd(), f".browser_profiles/{profile_name}_profile"))

    def start(self, retries=3, delay=5):
        """Khởi động trình duyệt tàng hình cực kỳ bền bỉ (Robust)"""
        for attempt in range(retries):
            opts = uc.ChromeOptions()
            if self.profile_dir:
                opts.add_argument(f"--user-data-dir={self.profile_dir}")
            
            # Chú ý: port phải truyền vào uc.Chrome() thay vì options
            PORT_MAP = {"bds": 9444, "alonhadat": 9445, "nhadat24h": 9446, "mogi": 9447}
            port = next((v for k, v in PORT_MAP.items() if k in (self.profile_name or "").lower()), 9450)
            
            opts.add_argument("--disable-blink-features=AutomationControlled")
            opts.add_argument("--start-maximized")
            opts.add_argument("--no-first-run")
            opts.add_argument("--no-default-browser-check")
            opts.add_argument("--no-sandbox")
            opts.add_argument("--disable-dev-shm-usage")
            
            # TỐI ƯU HÓA TỐC ĐỘ CỰC ĐẠI
            opts.page_load_strategy = 'eager' # Chỉ đợi DOMContentLoaded (Không chờ tải xong hình ảnh)
            opts.add_argument("--blink-settings=imagesEnabled=false") # Tắt hẳn hình ảnh từ nhân trình duyệt
            
            if self.headless:
                opts.add_argument("--headless=new")
                
            try:
                with _uc_lock:
                    self.driver = uc.Chrome(options=opts, port=port, user_multi_procs=True)
                    # Chờ và ping thử để xác nhận Chrome đã "sống" hẳn trước khi nhả Lock
                    time.sleep(2) 
                    
                    # TẠM TẮT TỐI ƯU SIÊU TỐC (Để User giải Captcha)
                    # self.driver.execute_cdp_cmd("Network.enable", {})
                    # self.driver.execute_cdp_cmd(
                    #     "Network.setBlockedURLs", {
                    #         "urls": [
                    #             "*.css", "*.jpg", "*.jpeg", "*.png", "*.gif", 
                    #             "*.woff", "*.woff2", "*.ttf", "*.svg", 
                    #             "*.mp4", "*.webp", "*analytics*", "*facebook*", "*google*"
                    #         ]
                    #     }
                    # )
                    
                    self.driver.get("about:blank")
                return self.driver
            except Exception as e:
                print(f"⚠️ [SeleniumEngine] Thử tạo Chrome lần {attempt + 1} thất bại: {e}")
                if self.driver:
                    try:
                        self.driver.quit()
                    except:
                        pass
                time.sleep(delay)
                
        raise RuntimeError(f"❌ Không thể khởi tạo Chrome cho {self.profile_name} sau {retries} lần thử!")

    def stop(self):
        """Đóng trình duyệt an toàn"""
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
            self.driver = None

    def __enter__(self):
        return self.start()

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()


class PlaywrightEngine:
    """
    Engine trình duyệt Playwright thuần túy (Async).
    Dùng cho: Mogi (trang không có Cloudflare nặng).
    Nhanh hơn Selenium nhờ chạy bất đồng bộ.
    """

    def __init__(self, headless=True):
        self.headless = headless
        self.browser = None
        self.context = None
        self.page = None

    async def start(self, playwright_instance):
        """Khởi động Playwright browser"""
        self.browser = await playwright_instance.chromium.launch(headless=self.headless)
        self.context = await self.browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        )
        self.page = await self.context.new_page()
        return self.page

    async def stop(self):
        """Đóng Playwright browser an toàn"""
        if self.browser:
            try:
                await self.browser.close()
            except Exception:
                pass
            self.browser = None
