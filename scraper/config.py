# VinhCrawler v1.0 — Cấu Hình Trung Tâm
import os
from dotenv import load_dotenv

load_dotenv()

# ---- DATABASE ----
DB_CONFIG = {
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "database": os.getenv("DB_NAME", "property_db"),
}

# ---- THỜI GIAN GIỚI HẠN (Gom time) ----
CUTOFF_DATE = "2026-01-01"   # Chỉ lấy tin từ ngày này trở đi
CUTOFF_STREAK = 100          # Nếu 100 tin liên tiếp < cutoff → BREAK

# ---- BATCH & RETRY ----
BATCH_SIZE = 50              # Gom 50 tin rồi mới flush 1 lần vào DB
MAX_RETRIES = 3              # Số lần retry tối đa cho mỗi request
RETRY_BACKOFF = [2, 4, 8]    # Exponential backoff (giây)
MAX_CONSECUTIVE_BLOCKS = 5   # Bị block 5 lần liên tiếp → dừng spider

# ---- TỐC ĐỘ CÀO ----
MIN_DELAY = 2.5              # Nghỉ tối thiểu giữa 2 request (giây)
MAX_DELAY = 5.0              # Nghỉ tối đa
RATE_LIMIT_DELAY = 20        # Nghỉ khi bị HTTP 429

# ---- ĐƯỜNG DẪN ----
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CHECKPOINT_DIR = os.path.join(DATA_DIR, "checkpoints")
LOG_DIR = os.path.join(DATA_DIR, "logs")
CSV_DIR = os.path.join(DATA_DIR, "raw")

# ---- DANH SÁCH QUẬN HUYỆN TP.HCM (cho BDS, Alonhadat, Mogi) ----
DISTRICTS = [
    "quan-1", "quan-2", "quan-3", "quan-4", "quan-5", "quan-6",
    "quan-7", "quan-8", "quan-9", "quan-10", "quan-11", "quan-12",
    "quan-binh-tan", "quan-binh-thanh", "quan-go-vap", "quan-phu-nhuan",
    "quan-tan-binh", "quan-tan-phu", "quan-thu-duc",
    "huyen-binh-chanh", "huyen-can-gio", "huyen-cu-chi",
    "huyen-hoc-mon", "huyen-nha-be"
]

# ---- DANH SÁCH QUẬN HUYỆN NHATOT (Dùng mã số riêng) ----
NHATOT_DISTRICTS = list(range(13096, 13122))
