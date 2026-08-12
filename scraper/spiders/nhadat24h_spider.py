import time
import random
import re
import unicodedata
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from scraper.spiders.base_spider import BaseSpider
from scraper.engine.stealth_browser import SeleniumEngine
from scraper.pipeline.date_filter import DateFilter
from scraper.config import DISTRICTS


class Nhadat24hSpider(BaseSpider):
    def __init__(self):
        super().__init__(name="nhadat24h")

    BLOCK_SIGNATURES = [
        "access denied",
        "cloudflare",
        "captcha",
    ]

    def _is_blocked_page(self, driver) -> bool:
        try:
            src = driver.page_source.lower()
            return any(sig in src for sig in self.BLOCK_SIGNATURES)
        except Exception:
            return False

    def _vn_lower(self, s):
        return unicodedata.normalize("NFC", (s or "")).lower()

    def _text_or_empty(self, element, selector, attr=None):
        try:
            el = element.find_element(By.CSS_SELECTOR, selector)
            if attr:
                return (el.get_attribute(attr) or "").strip()
            return (el.text or "").strip().replace("\n", " ")
        except:
            return ""

    def scrape(self, num_pages=50, resume=False):
        self.logger.info("🚀 Bắt đầu cào Nhadat24h.net...")

        engine = SeleniumEngine(profile_name="nhadat24h_profile")

        start_dist, start_page = 0, 1
        if resume:
            start_dist, start_page = self.checkpoint.get_resume_point(
                self.name, DISTRICTS
            )
            self.logger.info(f"📍 Resume từ quận index={start_dist}, trang={start_page}")

        try:
            driver = engine.start()
            wait = WebDriverWait(driver, 15)

            for d_idx in range(start_dist, len(DISTRICTS)):
                district = DISTRICTS[d_idx]
                self.logger.info(f">>> QUÉT: {district.upper()} <<<")
                self.date_filter.reset()

                page_start = start_page if d_idx == start_dist else 1

                nd_district = district
                if nd_district == "thanh-pho-thu-duc":
                    nd_district = "quan-thu-duc" # nhadat24h uses quan-thu-duc

                base_url = f"https://nhadat24h.net/nha-dat-ban-{nd_district}-tp-hcm"

                for page in range(page_start, num_pages + 1):
                    self.csv_writer.set_page(page)
                    if self.rate_limiter.should_stop():
                        return

                    if page == 1:
                        url = base_url
                    else:
                        url = f"{base_url}/page{page}"

                    page_ready = False
                    for attempt in range(3):
                        # Thêm coffee break giả lập con người
                        if page > 1 and page % random.randint(8, 12) == 0:
                            self.logger.info("☕ Tạm nghỉ (Coffee break) chống block...")
                            time.sleep(random.uniform(30.0, 90.0))
                        else:
                            time.sleep(random.uniform(4.0, 9.0))
                        driver.get(url)

                        try:
                            wait.until(
                                EC.presence_of_element_located((By.CSS_SELECTOR, "div[id^='divlistitemketquatimkiem_']"))
                            )
                            page_ready = True
                            break
                        except Exception:
                            if self._is_blocked_page(driver):
                                self.logger.warning(f"🚫 URL {url} bị chặn captcha. Chờ 60s...")
                                time.sleep(60)
                            else:
                                break
                    
                    if not page_ready and self._is_blocked_page(driver):
                        self.logger.error("❌ IP bị block. Dừng toàn bộ spider, đợi hệ thống resume với IP mới.")
                        self.save_checkpoint(district, page)
                        return # Thoát hẳn tiến trình
                    
                    is_end = not page_ready
                    cards = []
                    
                    if page_ready:
                        for _ in range(3):
                            cards = driver.find_elements(By.CSS_SELECTOR, "div[id^='divlistitemketquatimkiem_'] div[id^='descrip_'].dv-item")
                            if len(cards) >= 5:
                                break
                            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                            time.sleep(random.uniform(0.6, 0.9))

                    if is_end or not cards:
                        self.logger.info(f"Trang {page} không còn tin (hết dữ liệu). Chuyển quận!")
                        break

                    for card in cards:
                        try:
                            # Tiêu đề
                            title = self._text_or_empty(card, "a.a-title", attr="title")
                            if not title:
                                title = self._text_or_empty(card, "span.a-title-0")
                            if not title or "tin hết hạn" in title.lower():
                                continue

                            try:
                                source_url = card.find_element(By.CSS_SELECTOR, "a.a-title").get_attribute("href")
                            except:
                                continue

                            source_id = source_url.split("-ID")[-1] if "-ID" in source_url else ""
                            full_source_id = f"ND24H-{source_id}" if source_id else ""
                            
                            if full_source_id and full_source_id in self.dedup_filter._seen_ids:
                                self.dedup_filter.stats["duplicates"] += 1
                                continue

                            # Ngày đăng
                            time_str = self._text_or_empty(card, "p.time") or self._text_or_empty(card, "time")
                            posted_date = DateFilter.parse_date(time_str)

                            if posted_date and posted_date < self.date_filter.cutoff:
                                self.date_filter.old_streak += 1
                                self.date_filter.stats["filtered"] += 1
                                continue
                            else:
                                self.date_filter.old_streak = 0

                            # Giá
                            price_raw = self._text_or_empty(card, "label.a-txt-cl1")
                            if not price_raw:
                                try:
                                    price_raw = card.find_element(By.XPATH, ".//*[contains(text(),'Tỷ') or contains(text(),'Triệu')]").text.strip()
                                except: pass

                            # Diện tích
                            area_raw = self._text_or_empty(card, "label.a-txt-cl2")
                            
                            # Chi tiết description
                            try:
                                details = card.find_element(By.CSS_SELECTOR, ".reviewproperty1").text.strip()
                            except:
                                details = card.text.strip()
                                
                            # Mặt tiền
                            frontage_m = ""
                            m_front = re.search(r"mặt tiền[^0-9]*([0-9][0-9\.,]*)\s*m", self._vn_lower(details))
                            if m_front:
                                frontage_m = m_front.group(1).replace(",", ".")

                            # Đường vào
                            access_road_m = ""
                            m_road = re.search(r"(đường vào|lộ giới)[^\,\n\r]*(\d+(?:[.,]\d+)?)\s*m\b", self._vn_lower(card.text))
                            if m_road:
                                access_road_m = m_road.group(2).replace(",", ".")

                            # Tầng
                            floors = ""
                            m_floor = re.search(r"(\d+)\s*(?:tầng|lầu)\b", self._vn_lower(details))
                            if m_floor: floors = m_floor.group(1)

                            # Phòng ngủ
                            bedrooms = ""
                            m_bed = re.search(r"(\d+)\s*(phòng\s*ngủ|pn)\b", self._vn_lower(card.text))
                            if m_bed: bedrooms = m_bed.group(1)

                            # WC
                            bathrooms = ""
                            m_wc = re.search(r"(\d+)\s*(wc|vệ\s*sinh|phòng\s*tắm)\b", self._vn_lower(card.text))
                            if m_wc: bathrooms = m_wc.group(1)

                            # Chỗ để xe
                            garage = "Không"
                            if re.search(r"(\d+\s*chỗ\s*(?:để|đỗ)\s*(?:xe|ô ?tô|ôtô|oto))", card.text, flags=re.I) or re.search(r"\bgara\b", self._vn_lower(card.text)):
                                garage = "Có"

                            # Loại BĐS
                            property_type = ""
                            m_type = re.search(r"(Nhà\s*Mặt\s*Phố|Nhà\s*Mặt\s*Tiền|Nhà\s*Phố|Nhà\s*Riêng|Căn\s*Hộ\s*Chung\s*Cư|Chung\s*Cư|Căn\s*Hộ|Đất\s*Nền|Đất)", card.text, flags=re.I)
                            if m_type: property_type = m_type.group(1)

                            # Địa chỉ
                            address = ""
                            try:
                                review1 = card.find_element(By.CSS_SELECTOR, ".review1")
                                ex3_spans = review1.find_elements(By.CSS_SELECTOR, "span.ex3")
                                if len(ex3_spans) > 1: address = ex3_spans[-1].text.strip()
                            except: pass

                            listing_dict = {
                                "source_listing_id": full_source_id or source_url,
                                "title": title,
                                "price_raw": price_raw,
                                "area_raw": area_raw,
                                "price_per_sqm": "",
                                "address": address,
                                "district": district,
                                "posted_date": posted_date,
                                "bedrooms": bedrooms,
                                "bathrooms": bathrooms,
                                "floors": floors,
                                "garage": garage,
                                "dimensions": "",
                                "frontage_m": frontage_m,
                                "access_road_m": access_road_m,
                                "property_type": property_type,
                                "source": "Nhadat24h.net",
                                "description": "",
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
