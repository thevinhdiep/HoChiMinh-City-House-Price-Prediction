# VinhCrawler v1.0 — Orchestrator (Bộ Não Trung Tâm)
# Điều phối 4 Spider chạy song song + hỗ trợ Resume + Batch
import sys
import os
import argparse
import time
import concurrent.futures

# Đảm bảo import path đúng
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper.spiders.nhatot_spider import NhaTotSpider
from scraper.spiders.batdongsan_spider import BatdongsanSpider
from scraper.spiders.alonhadat_spider import AlonhadatSpider
from scraper.spiders.mogi_spider import MogiSpider
from scraper.spiders.nhadat24h_spider import Nhadat24hSpider
from scraper.pipeline.checkpoint import CheckpointManager


# ---- Mapping tên spider → Class tương ứng ----
SPIDER_MAP = {
    "nhatot": ("NhaTot (API)", NhaTotSpider),
    "batdongsan": ("Batdongsan (Selenium)", BatdongsanSpider),
    "alonhadat": ("Alonhadat (Selenium)", AlonhadatSpider),
    "mogi": ("Mogi (Playwright)", MogiSpider),
    "nhadat24h": ("Nhadat24h (Selenium)", Nhadat24hSpider),
}


def cleanup_zombies():
    print("🧹 Đang dọn dẹp tiến trình rác (Zombie) để tránh kẹt Port...")
    os.system("taskkill /F /IM chromedriver.exe /T >nul 2>&1")
    os.system("taskkill /F /IM undetected_chromedriver.exe /T >nul 2>&1")
    # Chỉ tiêu diệt những chrome.exe do tool mở (dựa trên port debug) để không tắt nhầm Chrome cá nhân của bạn
    os.system('wmic process where "name=\'chrome.exe\' and commandline like \'%--remote-debugging-port=9444%\'" call terminate >nul 2>&1')
    os.system('wmic process where "name=\'chrome.exe\' and commandline like \'%--remote-debugging-port=9445%\'" call terminate >nul 2>&1')

def run_crawlers(spider_name=None, num_pages=50, resume=False):
    """
    Chạy toàn bộ hoặc 1 spider riêng lẻ.
    
    Args:
        spider_name: Tên spider cần chạy (None = chạy tất cả)
        num_pages: Số trang tối đa cào mỗi quận
        resume: Có tiếp tục từ checkpoint cũ không
    """
    print("=" * 60)
    print("🏗️  VinhCrawler v1.0 — Công Cụ Cào BĐS Tự Build 100%")
    print("=" * 60)
    
    cleanup_zombies()

    # Hiển thị checkpoint hiện tại (nếu có)
    if resume:
        checkpoint = CheckpointManager()
        checkpoint.summary()

    # Xác định danh sách spider cần chạy
    if spider_name:
        if spider_name not in SPIDER_MAP:
            print(f"❌ Spider '{spider_name}' không tồn tại!")
            print(f"   Các spider hợp lệ: {', '.join(SPIDER_MAP.keys())}")
            return
        spiders_to_run = {spider_name: SPIDER_MAP[spider_name]}
    else:
        spiders_to_run = SPIDER_MAP

    num_workers = len(spiders_to_run)
    print(f"🚀 Khởi động {num_workers} luồng crawl | Số trang/quận: {num_pages} | Resume: {resume}")
    print("=" * 60)

    start_time = time.time()

    # Chạy song song bằng ThreadPoolExecutor
    try:
        def run_task(name, display_name, SpiderClass, pages, resume):
            try:
                SpiderClass().scrape(num_pages=pages, resume=resume)
                print(f"✅ Luồng [{display_name}] đã hoàn thành!")
            except Exception as e:
                print(f"❌ Luồng [{display_name}] gặp lỗi: {e}")

        with concurrent.futures.ThreadPoolExecutor(max_workers=num_workers) as executor:
            futures = []
            for i, (key, (display_name, SpiderClass)) in enumerate(spiders_to_run.items()):
                if i > 0:
                    time.sleep(5)
                future = executor.submit(run_task, key, display_name, SpiderClass, num_pages, resume)
                futures.append(future)

            for future in concurrent.futures.as_completed(futures):
                pass
    except KeyboardInterrupt:
        print("\n🛑 Nhận lệnh Dừng (Ctrl+C). Đang buộc thoát tất cả các luồng...")
        os._exit(1)

    elapsed = time.time() - start_time
    minutes = int(elapsed // 60)
    seconds = int(elapsed % 60)

    print("=" * 60)
    print(f"🏁 HOÀN TẤT! Tổng thời gian: {minutes} phút {seconds} giây")
    print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="VinhCrawler v1.0 — Công cụ cào BĐS tự build 100%"
    )
    parser.add_argument(
        "--spider", type=str, default=None,
        help="Chạy riêng 1 spider (nhatot, batdongsan, alonhadat, mogi, nhadat24h)"
    )
    parser.add_argument(
        "--pages", type=int, default=50,
        help="Số trang tối đa cào mỗi quận (mặc định: 50)"
    )
    parser.add_argument(
        "--restart", action="store_true",
        help="Xóa checkpoint và cào lại từ đầu"
    )

    args = parser.parse_args()
    
    # Mặc định luôn luôn resume, chỉ False khi có cờ --restart
    should_resume = not args.restart
    
    run_crawlers(
        spider_name=args.spider,
        num_pages=args.pages,
        resume=should_resume,
    )
