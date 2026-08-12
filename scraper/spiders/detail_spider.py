# VinhCrawler v2.0 — Detail Spider
# Quét sâu vào trang chi tiết để lấy attributes (Mặt tiền, Số tầng, v.v.)
import time
import psycopg2
import json
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from scraper.spiders.base_spider import BaseSpider
from scraper.engine.stealth_browser import SeleniumEngine
from scraper.config import DB_CONFIG

class DetailSpider(BaseSpider):
    def __init__(self):
        super().__init__(name="detail_spider")
        self.conn = None
        self._connect_db()

    def _connect_db(self):
        self.conn = psycopg2.connect(**DB_CONFIG)
        self.conn.autocommit = True

    def get_pending_urls(self, limit=100):
        """Lấy các URL chưa có attributes để cào"""
        cursor = self.conn.cursor()
        query = """
            SELECT id, source_url 
            FROM raw_listings 
            WHERE attributes IS NULL 
            AND source_url IS NOT NULL
            LIMIT %s;
        """
        cursor.execute(query, (limit,))
        results = cursor.fetchall()
        cursor.close()
        return results

    def update_listing(self, listing_id, description, attributes):
        """Cập nhật dữ liệu vào DB"""
        cursor = self.conn.cursor()
        query = """
            UPDATE raw_listings 
            SET description = %s, attributes = %s
            WHERE id = %s;
        """
        cursor.execute(query, (description, json.dumps(attributes, ensure_ascii=False), listing_id))
        cursor.close()

    def parse_batdongsan(self, driver):
        try:
            WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".re__pr-specs-content-item")))
        except:
            return "", {}

        description = ""
        try:
            description = driver.find_element(By.CSS_SELECTOR, ".re__detail-content").get_attribute("textContent").strip()
        except:
            pass

        attributes = {}
        try:
            items = driver.find_elements(By.CSS_SELECTOR, ".re__pr-specs-content-item")
            for item in items:
                title = item.find_element(By.CSS_SELECTOR, ".re__pr-specs-content-item-title").get_attribute("textContent").strip()
                value = item.find_element(By.CSS_SELECTOR, ".re__pr-specs-content-item-value").get_attribute("textContent").strip()
                attributes[title] = value
        except:
            pass

        return description, attributes

    def parse_alonhadat(self, driver):
        try:
            WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".property-detail")))
        except:
            return "", {}

        description = ""
        try:
            description = driver.find_element(By.CSS_SELECTOR, ".detail").get_attribute("textContent").strip()
        except:
            pass

        attributes = {}
        try:
            items = driver.find_elements(By.CSS_SELECTOR, "table td")
            for i in range(0, len(items)-1, 2):
                title = items[i].text.strip().replace(":", "")
                value = items[i+1].text.strip()
                if title:
                    attributes[title] = value
        except:
            pass

        return description, attributes

    def parse_nhatot(self, driver):
        # Nhatot client side rendered, just grab all parameter text
        time.sleep(3)
        description = ""
        try:
            description = driver.find_element(By.CSS_SELECTOR, ".adBody").text.strip()
        except:
            pass
            
        attributes = {}
        try:
            items = driver.find_elements(By.CSS_SELECTOR, ".media-body span")
            for item in items:
                text = item.text.strip()
                if ":" in text:
                    k, v = text.split(":", 1)
                    attributes[k.strip()] = v.strip()
        except:
            pass
        return description, attributes

    def parse_domain(self, driver, url):
        if "batdongsan.com.vn" in url:
            return self.parse_batdongsan(driver)
        elif "alonhadat.com.vn" in url:
            return self.parse_alonhadat(driver)
        elif "nhatot.com" in url or "chotot.com" in url:
            return self.parse_nhatot(driver)
        return "", {}

    def scrape(self, batch_limit=50):
        self.logger.info("🚀 Bắt đầu cào trang CHI TIẾT (Detail Crawler)...")
        
        urls = self.get_pending_urls(limit=batch_limit)
        if not urls:
            self.logger.info("✅ Không còn URL nào cần cào chi tiết!")
            return

        self.logger.info(f"Đã lấy {len(urls)} URLs. Khởi động Selenium...")
        engine = SeleniumEngine(profile_name="detail_profile")
        
        try:
            driver = engine.start()
            for i, (listing_id, url) in enumerate(urls):
                self.logger.info(f"[{i+1}/{len(urls)}] Đang vét: {url}")
                driver.get(url)
                
                # Chống Cloudflare & Đợi load
                time.sleep(2)
                
                desc, attrs = self.parse_domain(driver, url)
                
                if desc or attrs:
                    self.update_listing(listing_id, desc, attrs)
                    self.logger.info(f"  -> Thành công: Đã lưu {len(attrs)} thuộc tính.")
                else:
                    self.logger.warning(f"  -> Thất bại hoặc bị block: Không thấy nội dung.")
                
                self.rate_limiter.wait() # Delay an toàn
                
        except Exception as e:
            self.logger.error(f"Lỗi: {e}")
        finally:
            engine.stop()
            self.finish()
            if self.conn:
                self.conn.close()

if __name__ == "__main__":
    # Cấu hình log riêng cho spider nếu chạy độc lập
    import logging
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    spider = DetailSpider()
    # Tăng limit lên cao để vét cạn DB, thay vì chỉ test 10 link
    spider.scrape(batch_limit=1000)
