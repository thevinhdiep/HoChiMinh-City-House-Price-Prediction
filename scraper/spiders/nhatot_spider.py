# =============================================================
# VinhCrawler v1.0 — NhaTot Spider
# Cào dữ liệu từ NhaTot (ChotTot) bằng API thuần túy (requests)
# =============================================================
import requests
from scraper.spiders.base_spider import BaseSpider
from scraper.pipeline.date_filter import DateFilter
from scraper.config import NHATOT_DISTRICTS


class NhaTotSpider(BaseSpider):
    def __init__(self):
        super().__init__(name="nhatot")
        self.api_url = "https://gateway.chotot.com/v1/public/ad-listing"
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json, text/plain, */*",
        }

    def _fetch_page(self, district_id, page):
        """Gọi API NhaTot để lấy 1 trang tin đăng"""
        offset = (page - 1) * 20
        params = {
            "cg": "1000",
            "region_v2": "13000",
            "area_v2": str(district_id),
            "limit": "20",
            "o": str(offset),
            "st": "s,k"  # CHỈ LẤY MUA BÁN (Bỏ qua cho thuê)
        }
        resp = requests.get(
            self.api_url, params=params, headers=self.headers, timeout=10
        )
        resp.raise_for_status()
        return resp.json()

    def scrape(self, num_pages=50, resume=False):
        self.logger.info("🚀 Bắt đầu cào NhaTot bằng API thuần túy...")

        # Xác định vị trí tiếp tục (nếu resume)
        start_dist, start_page = 0, 1
        if resume:
            start_dist, start_page = self.checkpoint.get_resume_point(
                self.name, NHATOT_DISTRICTS
            )
            self.logger.info(f"📍 Resume từ quận index={start_dist}, trang={start_page}")

        try:
            for d_idx in range(start_dist, len(NHATOT_DISTRICTS)):
                district_id = NHATOT_DISTRICTS[d_idx]
                self.logger.info(f">>> QUÉT QUẬN/HUYỆN (ID: {district_id}) <<<")
                self.date_filter.reset()

                page_start = start_page if d_idx == start_dist else 1

                for page in range(page_start, num_pages + 1):
                    self.csv_writer.set_page(page)
                    if self.rate_limiter.should_stop():
                        self.logger.warning("🛑 Bị block quá nhiều. Dừng spider!")
                        return

                    # Gọi API với retry
                    result = self.retry_manager.execute_with_retry(
                        self._fetch_page, district_id, page
                    )
                    if result is None:
                        self.rate_limiter.on_rate_limited()
                        self.logger.error(f"Lỗi liên tục tại trang {page}. Dừng spider để không sót dữ liệu.")
                        return

                    self.rate_limiter.on_success()
                    ads = result.get("ads", [])

                    if not ads:
                        break  # Hết tin ở quận này

                    for item in ads:
                        try:
                            # Bỏ qua tin tài trợ hoặc sai định dạng
                            if "ad_id" not in item:
                                continue
                                
                            # KIỂM TRA CHẶT LẠI: Phải là loại 's' (Sale - Bán). Bỏ qua 'u' (Cho thuê)
                            if item.get("type") != "s":
                                continue
                                
                            # Bỏ qua luôn Phòng trọ (nếu lọt vào)
                            if item.get("category") == 1050:
                                continue

                            source_id = str(item["ad_id"])
                        except:
                            continue

                        # Pre-check dedup
                        sid = f"NT-{source_id}"
                        if sid in self.dedup_filter._seen_ids:
                            self.dedup_filter.stats["duplicates"] += 1
                            continue

                        # Parse ngày đăng
                        raw_date = item.get("list_time")
                        posted_date = DateFilter.parse_date(str(raw_date)) if raw_date else None

                        # Pre-check date
                        if posted_date and posted_date < self.date_filter.cutoff:
                            self.date_filter.old_streak += 1
                            self.date_filter.stats["filtered"] += 1
                            if self.date_filter.should_stop():
                                break
                            continue
                        else:
                            self.date_filter.old_streak = 0

                        # Fetch detail
                        try:
                            detail_resp = requests.get(
                                f"https://gateway.chotot.com/v2/public/ad-listing/{source_id}",
                                headers=self.headers,
                                timeout=10
                            )
                            detail_resp.raise_for_status()
                            ad_detail = detail_resp.json().get("ad", {})
                        except:
                            ad_detail = item

                        price_raw = ad_detail.get("price_string", item.get("price_string", "")).strip()
                        area_raw = f"{ad_detail.get('size', item.get('size', ''))}"
                        district = f"{ad_detail.get('area_name', item.get('area_name', ''))}, {ad_detail.get('region_name', item.get('region_name', ''))}"
                        description = str(ad_detail.get("body", item.get("body", "")))

                        # Extract attributes
                        bedrooms = str(ad_detail.get("rooms", ""))
                        bathrooms = str(ad_detail.get("toilets", ""))
                        floors = str(ad_detail.get("floors", ""))
                        frontage_m = str(ad_detail.get("width", ""))
                        
                        length = str(ad_detail.get("length", ""))
                        dimensions = f"{frontage_m}x{length}" if frontage_m and length else ""
                        
                        property_type = ad_detail.get("category_name", "")
                        address = ""
                        street_name = ad_detail.get("street_name")
                        street_number = ad_detail.get("street_number")
                        if street_name:
                            address = f"{street_number} {street_name}".strip()

                        listing_dict = {
                            "source_listing_id": sid,
                            "title": ad_detail.get("subject", item.get("subject", "")).strip(),
                            "price_raw": price_raw,
                            "area_raw": area_raw,
                            "price_per_sqm": "",
                            "address": address,
                            "district": district,
                            "posted_date": posted_date,
                            "bedrooms": bedrooms,
                            "bathrooms": bathrooms,
                            "floors": floors,
                            "garage": "",
                            "dimensions": dimensions,
                            "frontage_m": frontage_m,
                            "access_road_m": "",
                            "property_type": property_type,
                            "source": "Nhatot.com",
                            "description": description,
                            "source_url": f"https://nhatot.com/{source_id}.htm"
                        }

                        self.process_item(listing_dict)
                    if self.date_filter.should_stop():
                        self.logger.info(f"⏹️ Đã chạm mốc thời gian tại quận {district_id}. Chuyển quận!")
                        break

                    # Lưu checkpoint sau mỗi trang
                    self.save_checkpoint(district_id, page)
                    self.rate_limiter.wait()

        finally:
            self.finish()
