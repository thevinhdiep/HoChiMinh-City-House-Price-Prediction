import hashlib
# VinhCrawler v1.0 — Alonhadat Spider (Optimized Version)
# Cào dữ liệu từ alonhadat.com.vn bằng Selenium Undetected
# (Dựa trên bản git mẫu: Parse trực tiếp từ card, bỏ qua trang chi tiết để chống block)
import time
import random
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from scraper.spiders.base_spider import BaseSpider
from scraper.engine.stealth_browser import SeleniumEngine
from scraper.pipeline.date_filter import DateFilter
from scraper.config import DISTRICTS


class AlonhadatSpider(BaseSpider):
    def __init__(self):
        super().__init__(name="alonhadat")

    BLOCK_SIGNATURES = [
        "truy cập quá nhiều",
        "vui lòng thử lại sau",
        "xác minh không phải",
    ]

    def _is_blocked_page(self, driver) -> bool:
        try:
            src = driver.page_source.lower()
            return any(sig in src for sig in self.BLOCK_SIGNATURES)
        except Exception:
            return False

    def _text_or_empty(self, element, selector):
        try:
            el = element.find_element(By.CSS_SELECTOR, selector)
            return el.text.strip().replace("\n", " ")
        except:
            return ""

    def _only_number(self, text):
        if not text:
            return ""
        m = re.search(r"\d+", text)
        return m.group(0) if m else ""

    def scrape(self, num_pages=50, resume=False):
        self.logger.info("🚀 Bắt đầu cào Alonhadat.com.vn (Bản tối ưu: Parse trực tiếp từ Card)...")

        engine = SeleniumEngine(profile_name="alonhadat_profile")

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
                self.logger.info(f">>> QUÉT: {district.upper()} <<<")
                self.date_filter.reset()

                page_start = start_page if d_idx == start_dist else 1

                for page in range(page_start, num_pages + 1):
                    self.csv_writer.set_page(page)
                    if self.rate_limiter.should_stop():
                        return

                    ALONHADAT_DISTRICT_IDS = {
                        "quan-1": 132, "quan-2": 133, "quan-3": 134, "quan-4": 135,
                        "quan-5": 136, "quan-6": 137, "quan-7": 138, "quan-8": 139,
                        "quan-9": 140, "quan-10": 141, "quan-11": 142, "quan-12": 143,
                        "quan-binh-tan": 144, "quan-binh-thanh": 145, "quan-go-vap": 146,
                        "quan-phu-nhuan": 147, "quan-tan-binh": 148, "quan-tan-phu": 149,
                        "thanh-pho-thu-duc": 150, "huyen-binh-chanh": 151, "huyen-can-gio": 152,
                        "huyen-cu-chi": 153, "huyen-hoc-mon": 154, "huyen-nha-be": 155,
                    }

                    alon_district = district
                    if alon_district == "quan-thu-duc":
                        alon_district = "thanh-pho-thu-duc"

                    district_id = ALONHADAT_DISTRICT_IDS.get(alon_district)
                    if not district_id:
                        continue
                        
                    base_url = f"https://alonhadat.com.vn/nha-dat/can-ban/nha-dat/ho-chi-minh/{district_id}/{alon_district}"
                    if page == 1:
                        urls = [f"{base_url}.html"]
                    else:
                        urls = [
                            f"{base_url}/trang--{page}.html"
                        ]

                    page_ready = False
                    is_end_of_data = False
                    
                    for url in urls:
                        # Thêm coffee break giả lập con người (cứ mỗi 8-12 trang thì nghỉ dài)
                        if page > 1 and page % random.randint(8, 12) == 0:
                            self.logger.info("☕ Tạm nghỉ (Coffee break) chống block...")
                            time.sleep(random.uniform(30.0, 90.0))
                        else:
                            time.sleep(random.uniform(4.0, 9.0))
                            
                        driver.get(url)
                        try:
                            WebDriverWait(driver, 10).until(
                                EC.presence_of_element_located((By.CSS_SELECTOR, ".property-item"))
                            )
                            page_ready = True
                            self.logger.info(f"✅ URL hoạt động: {url}")
                            break # Thoát khỏi vòng lặp URL nếu load thành công
                        except Exception:
                            if self._is_blocked_page(driver):
                                self.logger.warning(f"🚫 URL {url} bị chặn captcha. Đang thử URL khác...")
                                continue # Bị chặn thì thử url khác
                            else:
                                # Không bị chặn nhưng cũng không có dữ liệu -> Hết trang
                                is_end_of_data = True
                                break

                    # Nếu duyệt hết các URL mà vẫn không được
                    if not page_ready and not is_end_of_data:
                        if self._is_blocked_page(driver):
                            backoff_seconds = [60, 180, 360]
                            unblocked = False
                            for attempt, wait_s in enumerate(backoff_seconds, start=1):
                                self.logger.warning(
                                    f"🚫 Bị chặn rate-limit tại trang {page}. "
                                    f"Nghỉ {wait_s}s rồi thử lại (lần {attempt}/{len(backoff_seconds)})..."
                                )
                                time.sleep(wait_s)
                                try:
                                    driver.get(url)
                                    WebDriverWait(driver, 20).until(
                                        EC.presence_of_element_located((By.CSS_SELECTOR, ".property-item"))
                                    )
                                    unblocked = True
                                    page_ready = True
                                    self.logger.info("✅ Đã hết bị chặn, tiếp tục cào.")
                                    break
                                except Exception:
                                    if not self._is_blocked_page(driver):
                                        is_end_of_data = True
                                        break
                                    continue

                            if not unblocked and not is_end_of_data:
                                self.logger.error("❌ IP bị block. Dừng toàn bộ spider, đợi hệ thống resume với IP mới.")
                                self.save_checkpoint(district, page)
                                return # THAY VÌ BREAK! Thoát hẳn tiến trình để đổi IP.
                        else:
                            is_end_of_data = True

                    if is_end_of_data:
                        self.logger.info(f"Trang {page} không còn tin (hết dữ liệu thật). Chuyển quận!")
                        break

                    listings = driver.find_elements(By.CSS_SELECTOR, ".property-item")
                    if not listings:
                        break

                    for item in listings:
                        try:
                            title = self._text_or_empty(item, "h3.property-title")
                            if not title:
                                continue
                                
                            source_url = item.find_element(By.CSS_SELECTOR, "a.link").get_attribute("href")
                            source_id = source_url.split("-")[-1].replace(".html", "")
                            full_source_id = f"ALN-{source_id}"

                            if full_source_id in self.dedup_filter._seen_ids:
                                self.dedup_filter.stats["duplicates"] += 1
                                continue

                            # Cào ngày đăng
                            try:
                                date_elem = item.find_element(By.CSS_SELECTOR, "time.created-date")
                                txt = (date_elem.text or "").strip()
                                dt_attr = (date_elem.get_attribute("datetime") or "").strip()
                                posted_date = DateFilter.parse_date(txt or dt_attr)
                            except Exception:
                                posted_date = None

                            if posted_date and posted_date < self.date_filter.cutoff:
                                self.date_filter.old_streak += 1
                                self.date_filter.stats["filtered"] += 1
                                continue
                            else:
                                self.date_filter.old_streak = 0

                            # Giá
                            try:
                                p = item.find_element(By.CSS_SELECTOR, 'span.price [itemprop="price"]')
                                price_raw = (p.text or "").strip()
                            except:
                                price_raw = self._text_or_empty(item, "span.price")

                            # Diện tích
                            area_raw = self._text_or_empty(item, "span.area").replace("Diện tích:", "").replace("DT:", "").strip()
                            if not area_raw:
                                try:
                                    wrap = item.find_element(By.CSS_SELECTOR, "div")
                                    m = re.search(r"(\d+[\,\.]?\d*)\s*m²", wrap.text)
                                    area_raw = f"{m.group(1)} m²" if m else ""
                                except: pass

                            # Số phòng, tầng, địa chỉ
                            floors = self._only_number(self._text_or_empty(item, "span.floors"))
                            bedrooms = self._only_number(self._text_or_empty(item, "span.bedroom"))
                            
                            s1 = self._text_or_empty(item, "div.property-address p.new-address")
                            s2 = self._text_or_empty(item, "div.property-address p.old-address")
                            address = s1 if s1 else s2

                            # Kích thước
                            dimensions = ""
                            try:
                                container = item.find_element(By.XPATH, './/*[contains(normalize-space(.),"KT")]')
                                m = re.search(r"KT[:\s]*([0-9xX\.\,]+m?\s*[0-9xX\.\,]*m?)", container.text)
                                if m: dimensions = m.group(1).strip()
                            except:
                                dimensions = self._text_or_empty(item, "span.size")

                            # Chỗ để xe
                            garage = "Không"
                            try:
                                park = item.find_element(By.CSS_SELECTOR, "span.parking")
                                try:
                                    val = park.find_element(By.CSS_SELECTOR, 'meta[itemprop="value"]').get_attribute("content") or ""
                                    if val.lower() in ("true", "1", "yes"): garage = "Có"
                                except:
                                    lbl = self._text_or_empty(park, 'span[itemprop="name"]')
                                    if lbl: garage = "Có"
                            except: pass

                            listing_dict = {
                                "source_listing_id": full_source_id,
                                "title": title,
                                "price_raw": price_raw,
                                "area_raw": area_raw,
                                "price_per_sqm": "",
                                "address": address,
                                "district": district,
                                "posted_date": posted_date,
                                "bedrooms": bedrooms,
                                "bathrooms": "",
                                "floors": floors,
                                "garage": garage,
                                "dimensions": dimensions,
                                "frontage_m": self._text_or_empty(item, "span.street-width"),
                                "access_road_m": "",
                                "property_type": "", # Có thể infer từ title sau ở bước clean
                                "source": "Alonhadat.com.vn",
                                "description": "", # Bỏ qua description để chống block
                                "source_url": source_url,
                            }
                            self.process_item(listing_dict)

                        except Exception as e:
                            self.logger.debug(f"Lỗi parse card: {e}")

                    if self.date_filter.should_stop():
                        self.logger.info(f"⏹️ Chạm mốc thời gian tại {district}. Chuyển quận!")
                        break

                    self.save_checkpoint(district, page)
                    self.logger.info(f"Đã quét trang {page} của {district}")
                    self.rate_limiter.wait()

        finally:
            engine.stop()
            self.finish()