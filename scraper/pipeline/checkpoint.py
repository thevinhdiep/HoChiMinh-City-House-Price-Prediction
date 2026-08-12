# VinhCrawler v1.0 — Checkpoint Manager
# Lưu và khôi phục vị trí cào dở dang (Resume sau crash)
import os
import json
import datetime
from scraper.config import CHECKPOINT_DIR


class CheckpointManager:
    """
    Lưu trạng thái cào vào file JSON.
    Khi bot bị crash hoặc người dùng tắt máy, lần chạy tiếp theo
    sẽ đọc checkpoint và nhảy thẳng đến vị trí dở dang.
    """

    CHECKPOINT_FILE = os.path.join(CHECKPOINT_DIR, "crawl_state.json")

    def __init__(self):
        self._state = self._load()

    def _load(self):
        """Đọc checkpoint từ file JSON"""
        if os.path.exists(self.CHECKPOINT_FILE):
            try:
                with open(self.CHECKPOINT_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return {}

    def save(self):
        """Ghi checkpoint xuống file JSON"""
        os.makedirs(CHECKPOINT_DIR, exist_ok=True)
        self._state["last_saved"] = datetime.datetime.now().isoformat()
        with open(self.CHECKPOINT_FILE, "w", encoding="utf-8") as f:
            json.dump(self._state, f, ensure_ascii=False, indent=2)

    def update_spider(self, spider_name, district, page, total_saved):
        """
        Cập nhật tiến trình của một spider cụ thể.
        
        Args:
            spider_name: Tên spider ("batdongsan", "nhatot", ...)
            district: Quận/huyện đang cào
            page: Trang đang cào
            total_saved: Tổng số tin đã lưu
        """
        # Đọc lại từ file để tránh ghi đè (Race Condition) do chạy đa luồng
        fresh_state = self._load()
        fresh_state[spider_name] = {
            "current_district": str(district),
            "current_page": page,
            "total_saved": total_saved,
            "updated_at": datetime.datetime.now().isoformat(),
        }
        self._state = fresh_state
        self.save()

    def get_spider_state(self, spider_name):
        """
        Lấy trạng thái cào dở của một spider.
        
        Returns:
            dict: {"current_district": ..., "current_page": ..., "total_saved": ...}
            hoặc None nếu chưa có checkpoint
        """
        return self._state.get(spider_name)

    def get_resume_point(self, spider_name, districts_list):
        """
        Tính toán vị trí tiếp tục cào.
        
        Args:
            spider_name: Tên spider
            districts_list: Danh sách quận huyện
            
        Returns:
            tuple: (district_index, page_number) để tiếp tục cào
        """
        state = self.get_spider_state(spider_name)
        if not state:
            return 0, 1  # Bắt đầu từ đầu

        saved_district = state.get("current_district")
        saved_page = state.get("current_page", 1)

        # Tìm vị trí quận trong danh sách
        for i, d in enumerate(districts_list):
            if str(d) == saved_district:
                return i, saved_page + 1

        return 0, 1  # Không tìm thấy → bắt đầu lại

    def clear(self):
        """Xóa toàn bộ checkpoint (bắt đầu lại từ đầu)"""
        self._state = {}
        if os.path.exists(self.CHECKPOINT_FILE):
            os.remove(self.CHECKPOINT_FILE)

    def summary(self):
        """In tóm tắt trạng thái checkpoint hiện tại"""
        if not self._state:
            print("📋 Checkpoint: Trống (chưa có phiên cào nào)")
            return

        print("📋 === CHECKPOINT HIỆN TẠI ===")
        for key, val in self._state.items():
            if key in ("last_saved",):
                print(f"   Lưu lần cuối: {val}")
            elif isinstance(val, dict):
                print(f"   🕷️ {key}: Quận={val.get('current_district')} | "
                      f"Trang={val.get('current_page')} | "
                      f"Đã lưu={val.get('total_saved', 0)} tin")
        print("=" * 40)
