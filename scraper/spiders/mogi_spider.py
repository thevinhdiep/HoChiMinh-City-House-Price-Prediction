# VinhCrawler v1.0 — Mogi Spider
# Cào dữ liệu từ mogi.vn bằng Playwright thuần túy (Async)
import asyncio
import hashlib
from playwright.async_api import async_playwright
from scraper.spiders.base_spider import BaseSpider
from scraper.engine.stealth_browser import PlaywrightEngine
from scraper.pipeline.date_filter import DateFilter
from scraper.config import DISTRICTS


class MogiSpider(BaseSpider):
    def __init__(self):
        super().__init__(name="mogi")

    async def _crawl_async(self, num_pages, resume):
        self.logger.info("🚀 Bắt đầu cào Mogi.vn (Playwright thuần túy)...")

        start_dist, start_page = 0, 1
        if resume:
            start_dist, start_page = self.checkpoint.get_resume_point(
                self.name, DISTRICTS
            )
            self.logger.info(f"📍 Resume từ quận index={start_dist}, trang={start_page}")

        async with async_playwright() as pw:
            engine = PlaywrightEngine(headless=True)
            page = await engine.start(pw)

            try:
                for d_idx in range(start_dist, len(DISTRICTS)):
                    district = DISTRICTS[d_idx]
                    self.logger.info(f">>> QUÉT: {district.upper()} <<<")
                    self.date_filter.reset()

                    page_start = start_page if d_idx == start_dist else 1

                    for p_num in range(page_start, num_pages + 1):
                        self.csv_writer.set_page(p_num)
                        if self.rate_limiter.should_stop():
                            return

                        url = f"https://mogi.vn/ho-chi-minh/{district}/mua-nha-dat?cp={p_num}"

                        try:
                            await page.goto(url, timeout=30000, wait_until="domcontentloaded")
                            await page.wait_for_selector("ul.props li", timeout=10000)
                        except Exception:
                            self.logger.warning(f"Hết dữ liệu hoặc lỗi trang {p_num}")
                            break

                        items = await page.locator("ul.props li").all()
                        if not items:
                            break

                        for item in items:
                            try:
                                title_elems = await item.locator(".prop-title").all_text_contents()
                                title = title_elems[0].strip() if title_elems else ""
                                if not title:
                                    continue

                                price_elems = await item.locator(".price").all_text_contents()
                                price_raw = price_elems[0].strip() if price_elems else ""

                                area_elems = await item.locator(".prop-attr li").all_text_contents()
                                area_raw = ""
                                bedrooms = ""
                                bathrooms = ""
                                
                                for elem in area_elems:
                                    text = elem.strip()
                                    if "m2" in text.lower():
                                        area_raw = text
                                    elif "pn" in text.lower():
                                        bedrooms = text.lower().replace("pn", "").strip()
                                    elif "wc" in text.lower():
                                        bathrooms = text.lower().replace("wc", "").strip()

                                dist_elems = await item.locator(".prop-addr").all_text_contents()
                                dist = dist_elems[0].strip() if dist_elems else ""

                                source_url = await item.locator("a.link-overlay").get_attribute("href")

                                # Cào ngày đăng
                                try:
                                    date_elems = await item.locator(".prop-created").all_text_contents()
                                    if not date_elems:
                                        date_elems = await item.locator(".prop-date").all_text_contents()
                                    posted_date = DateFilter.parse_date(date_elems[0].strip()) if date_elems else None
                                except Exception:
                                    posted_date = None

                                source_id = hashlib.md5(title.encode()).hexdigest()[:10]

                                self.process_item({
                                    "source_listing_id": f"MOGI-{source_id}",
                                    "title": title,
                                    "price_raw": price_raw.strip() if price_raw else "",
                                    "area_raw": area_raw,
                                    "price_per_sqm": "",
                                    "address": dist,
                                    "district": dist,
                                    "posted_date": posted_date,
                                    "bedrooms": bedrooms,
                                    "bathrooms": bathrooms,
                                    "floors": "",
                                    "garage": "",
                                    "dimensions": "",
                                    "frontage_m": "",
                                    "access_road_m": "",
                                    "property_type": "",
                                    "source": "Mogi.vn",
                                    "description": "",
                                    "source_url": source_url
                                })
                            except Exception:
                                pass

                        if self.date_filter.should_stop():
                            self.logger.info(f"⏹️ Chạm mốc thời gian tại {district}. Chuyển quận!")
                            break

                        self.save_checkpoint(district, p_num)
                        self.logger.info(f"Đã quét trang {p_num} của {district}")

                        # Rate limit (async sleep)
                        import random
                        if p_num > 1 and p_num % random.randint(8, 12) == 0:
                            self.logger.info("☕ Tạm nghỉ (Coffee break) chống block...")
                            await asyncio.sleep(random.uniform(30.0, 90.0))
                        else:
                            await asyncio.sleep(random.uniform(2.5, 5.0))

            finally:
                await engine.stop()

    def scrape(self, num_pages=50, resume=False):
        try:
            asyncio.run(self._crawl_async(num_pages, resume))
        finally:
            self.finish()
