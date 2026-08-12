import hashlib
# VinhCrawler v1.0 — Batdongsan Spider
# Cào dữ liệu từ batdongsan.com.vn bằng Selenium Undetected
import time
import random
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from scraper.spiders.base_spider import BaseSpider
from scraper.engine.stealth_browser import SeleniumEngine
from scraper.pipeline.date_filter import DateFilter
from scraper.config import DISTRICTS


class BatdongsanSpider(BaseSpider):
    def __init__(self):
        super().__init__(name="batdongsan")

    # Các câu chữ đặc trưng của trang bị CHẶN RATE-LIMIT
    BLOCK_SIGNATURES = [
        "xác minh bạn là người",
        "kiểm tra xem kết nối",
        "cloudflare",
        "bảo mật bởi",
        "hãy giải quyết thử thách"
    ]

    def _is_blocked_page(self, driver) -> bool:
        try:
            src = driver.page_source.lower()
            return any(sig in src for sig in self.BLOCK_SIGNATURES)
        except Exception:
            return False

    def scrape(self, num_pages=50, resume=False):
        self.logger.info("🚀 Bắt đầu cào Batdongsan.com.vn (Selenium UC)...")

        engine = SeleniumEngine(profile_name="bds_profile")

        # Xác định vị trí tiếp tục
        start_dist, start_page = 0, 1
        if resume:
            start_dist, start_page = self.checkpoint.get_resume_point(
                self.name, DISTRICTS
            )
            self.logger.info(f"📍 Resume từ quận index={start_dist}, trang={start_page}")

        try:
            driver = engine.start()

            for d_idx in range(start_dist, len(DISTRICTS)):
                district = DISTRICTS[d_idx]
                base_url = f"https://batdongsan.com.vn/nha-dat-ban-{district}"
                self.logger.info(f">>> QUÉT: {district.upper()} <<<")
                self.date_filter.reset()

                page_start = start_page if d_idx == start_dist else 1

                for page in range(page_start, num_pages + 1):
                    self.csv_writer.set_page(page)
                    if self.rate_limiter.should_stop():
                        return

                    url = f"{base_url}/p{page}" if page > 1 else base_url
                    
                    # Thêm coffee break giả lập con người
                    if page > 1 and page % random.randint(8, 12) == 0:
                        self.logger.info("☕ Tạm nghỉ (Coffee break) chống block...")
                        time.sleep(random.uniform(30.0, 90.0))
                    else:
                        time.sleep(random.uniform(4.0, 9.0))
                        
                    driver.get(url)

                    # Chờ Cloudflare xong + nội dung tải
                    page_ready = False
                    is_end_of_data = False
                    
                    try:
                        WebDriverWait(driver, 15).until(
                            EC.presence_of_element_located(
                                (By.CSS_SELECTOR, ".js__card")
                            )
                        )
                        page_ready = True
                    except Exception:
                        if self._is_blocked_page(driver):
                            backoff_seconds = [60, 180, 360]
                            unblocked = False
                            for attempt, wait_s in enumerate(backoff_seconds, start=1):
                                self.logger.warning(
                                    f"🚫 Bị chặn tại trang {page} ({district}). "
                                    f"Nghỉ {wait_s}s rồi thử lại (lần {attempt}/{len(backoff_seconds)})..."
                                )
                                time.sleep(wait_s)
                                try:
                                    driver.get(url)
                                    WebDriverWait(driver, 15).until(
                                        EC.presence_of_element_located((By.CSS_SELECTOR, ".js__card"))
                                    )
                                    unblocked = True
                                    page_ready = True
                                    self.logger.info("✅ Đã hết bị chặn, tiếp tục cào bình thường.")
                                    break
                                except Exception:
                                    if not self._is_blocked_page(driver):
                                        is_end_of_data = True
                                        break
                                    continue
                            
                            if not unblocked and not is_end_of_data:
                                self.logger.error("❌ IP bị block. Dừng toàn bộ spider, đợi hệ thống resume với IP mới.")
                                self.save_checkpoint(district, page)
                                return # THAY VÌ BREAK!
                        else:
                            # Thực sự hết dữ liệu
                            is_end_of_data = True
                            
                    if is_end_of_data or not page_ready:
                        self.logger.info(f"Hết dữ liệu thật sự ở trang {page} của {district}")
                        break

                    # First pass: gather items on list page
                    listings = driver.find_elements(By.CSS_SELECTOR, ".js__card")
                    if not listings:
                        break

                    list_items = []
                    for item in listings:
                        try:
                            try:
                                source_url = item.find_element(By.CSS_SELECTOR, "a.js__product-link-for-product-id").get_attribute("href")
                            except:
                                source_url = None
                                
                            source_id = item.get_attribute("prid") if item.get_attribute("prid") else hashlib.md5(source_url.encode()).hexdigest()[:10]
                            title = item.find_element(By.CSS_SELECTOR, ".js__card-title").get_attribute("textContent").strip()
                            
                            try:
                                date_elem = item.find_element(By.CSS_SELECTOR, ".re__card-published-info span")
                                posted_date = DateFilter.parse_date(date_elem.get_attribute("textContent").strip())
                            except Exception:
                                posted_date = None

                            try:
                                price_raw = item.find_element(By.CSS_SELECTOR, ".re__card-config-price").get_attribute("textContent").strip()
                            except: price_raw = ""
                            try:
                                area_raw = item.find_element(By.CSS_SELECTOR, ".re__card-config-area").get_attribute("textContent").strip()
                            except: area_raw = ""
                            
                            if not title or not source_url:
                                continue

                            list_items.append({
                                "source_id": f"BDS-{source_id}",
                                "title": title,
                                "source_url": source_url,
                                "posted_date": posted_date,
                                "price_raw": price_raw,
                                "area_raw": area_raw
                            })
                        except Exception:
                            pass

                    # Second pass: fetch detail pages using multiple tabs
                    original_window = driver.current_window_handle
                    CHUNK_SIZE = 10
                    
                    # Pre-filter valid items to crawl
                    valid_items = []
                    for item_data in list_items:
                        sid = item_data["source_id"]
                        try:
                            if sid in self.dedup_filter._seen_ids:
                                self.dedup_filter.stats["duplicates"] += 1
                                continue
                            if item_data["posted_date"] and item_data["posted_date"] < self.date_filter.cutoff:
                                self.date_filter.old_streak += 1
                                self.date_filter.stats["filtered"] += 1
                                if self.date_filter.should_stop():
                                    break
                                continue
                            else:
                                self.date_filter.old_streak = 0
                        except Exception:
                            pass
                        valid_items.append(item_data)

                    script = """
                    var cb = arguments[arguments.length - 1];
                    fetch(arguments[0])
                        .then(r => r.text())
                        .then(html => {
                            var parser = new DOMParser();
                            var doc = parser.parseFromString(html, 'text/html');
                            var data = {
                                description: doc.querySelector('.re__detail-content') ? doc.querySelector('.re__detail-content').textContent.trim() : '',
                                address: doc.querySelector('.re__pr-short-description') ? doc.querySelector('.re__pr-short-description').textContent.trim() : '',
                                price_raw: '', area_raw: '', bedrooms: '', bathrooms: '', floors: '', frontage_m: '', access_road_m: '', dimensions: '', property_type: '', garage: '', price_per_sqm: ''
                            };
                            var items = doc.querySelectorAll('.re__pr-specs-content-item');
                            items.forEach(spec => {
                                var titleEl = spec.querySelector('.re__pr-specs-content-item-title');
                                var valEl = spec.querySelector('.re__pr-specs-content-item-value');
                                if (!titleEl || !valEl) return;
                                var title = titleEl.textContent.trim().toLowerCase();
                                var val = valEl.textContent.trim();
                                if (title.includes('mức giá') || title === 'giá') data.price_raw = val;
                                else if (title.includes('diện tích')) data.area_raw = val;
                                else if (title.includes('phòng ngủ')) data.bedrooms = val;
                                else if (title.includes('toilet') || title.includes('phòng tắm')) data.bathrooms = val;
                                else if (title.includes('số tầng') || title.includes('số lầu') || title.includes('tầng')) data.floors = val;
                                else if (title.includes('mặt tiền') || title.includes('chiều ngang')) data.frontage_m = val;
                                else if (title.includes('đường vào') || title.includes('đường trước nhà')) data.access_road_m = val;
                                else if (title.includes('loại hình') || title.includes('loại bđs')) data.property_type = val;
                                else if (title.includes('gara') || title.includes('chỗ để xe')) data.garage = val;
                                else if (title.includes('kích thước')) data.dimensions = val;
                                else if (title.includes('đơn giá')) data.price_per_sqm = val;
                            });
                            cb(data);
                        })
                        .catch(e => cb({error: e.toString()}));
                    """
                    
                    for matched_item in valid_items:
                        try:
                            # TỐI ƯU SIÊU TỐC: Không mở tab, dùng JS fetch ngầm lấy data
                            data = driver.execute_async_script(script, matched_item["source_url"])
                            
                            if data and not data.get("error"):
                                listing_dict = {
                                    "source_listing_id": matched_item["source_id"],
                                    "title": matched_item["title"],
                                    "price_raw": data.get("price_raw") or matched_item.get("price_raw", ""),
                                    "area_raw": data.get("area_raw") or matched_item.get("area_raw", ""),
                                    "price_per_sqm": data.get("price_per_sqm", ""),
                                    "address": data.get("address", ""),
                                    "district": district,
                                    "posted_date": matched_item["posted_date"],
                                    "bedrooms": data.get("bedrooms", ""),
                                    "bathrooms": data.get("bathrooms", ""),
                                    "floors": data.get("floors", ""),
                                    "garage": data.get("garage", ""),
                                    "dimensions": data.get("dimensions", ""),
                                    "frontage_m": data.get("frontage_m", ""),
                                    "access_road_m": data.get("access_road_m", ""),
                                    "property_type": data.get("property_type", ""),
                                    "source": "Batdongsan.com.vn",
                                    "description": data.get("description", ""),
                                    "source_url": matched_item["source_url"],
                                }
                                self.process_item(listing_dict)
                            time.sleep(0.5) # Nghỉ nửa giây giữa các request để tránh rate-limit
                        except Exception as e:
                            self.logger.debug(f"Lỗi fetch JS: {e}")
                            pass
                    if self.date_filter.should_stop():
                        self.logger.info(f"⏹️ Chạm mốc thời gian tại {district}. Chuyển quận!")
                        break
                    self.save_checkpoint(district, page)
                    self.logger.info(f"Đã quét trang {page} của {district}")
                    self.rate_limiter.wait()
        finally:
            engine.stop()
            self.finish()
