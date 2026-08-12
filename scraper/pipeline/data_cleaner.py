import os
import re
import psycopg2
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Load biến môi trường
load_dotenv()
db_url = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
engine = create_engine(db_url)

def clean_price(price_str):
    """
    Chuyển đổi chuỗi giá thành số nguyên (VNĐ).
    Ví dụ: '3.5 tỷ' -> 3500000000, '900 triệu' -> 900000000, '2 tỷ 800 triệu' -> 2800000000
    """
    if pd.isna(price_str) or not price_str:
        return None
    
    price_str = str(price_str).lower().strip()
    if 'thỏa thuận' in price_str:
        return None
        
    total_vnd = 0
    
    # Tìm Tỷ
    match_ty = re.search(r'([\d\,\.]+)\s*tỷ', price_str)
    if match_ty:
        num = float(match_ty.group(1).replace(',', '.'))
        total_vnd += int(num * 1_000_000_000)
        
    # Tìm Triệu
    match_trieu = re.search(r'([\d\,\.]+)\s*triệu', price_str)
    if match_trieu:
        num = float(match_trieu.group(1).replace(',', '.'))
        # Nếu có chữ tỷ nhưng có phẩy thập phân (VD: 1.5 tỷ 300 triệu -> trùng lặp, cần cẩn thận)
        # Thường là: 2 tỷ 800 triệu
        total_vnd += int(num * 1_000_000)
        
    if total_vnd > 0:
        return total_vnd
        
    # Nếu chỉ có số (VD: 3500000000)
    try:
        clean_num = re.sub(r'[^\d]', '', price_str)
        if clean_num:
            val = int(clean_num)
            if val < 1000: # Nếu nhập 3.5 -> 35 (có thể là tỷ)
                pass
            return val
    except:
        pass
        
    return None

def clean_area(area_str):
    """
    Chuyển đổi chuỗi diện tích thành số float (m2).
    Ví dụ: '64 m2', '68 m²', '87.5'
    """
    if pd.isna(area_str) or not area_str:
        return None
    
    try:
        clean_str = str(area_str).lower().replace(',', '.')
        match = re.search(r'([\d\.]+)', clean_str)
        if match:
            return float(match.group(1))
    except:
        pass
    return None

def clean_district(district_str):
    """
    Chuẩn hóa tên Quận/Huyện về định dạng chuẩn: 'Quận X', 'Huyện Y'.
    """
    if pd.isna(district_str) or not district_str:
        return None
        
    d = str(district_str).lower()
    
    # Map từ slug (của alonhadat, batdongsan)
    d = d.replace('quan-', 'Quận ').replace('huyen-', 'Huyện ')
    
    # Tách phần trước dấu phẩy (nếu có Tp Hồ Chí Minh)
    d = d.split(',')[0].strip()
    
    # Capitalize chuẩn (Quận 1, Huyện Nhà Bè)
    d = d.title().replace('Tp', 'TP').replace('Tphcm', 'TPHCM')
    return d

def clean_integer(text):
    if pd.isna(text) or not text:
        return None
    match = re.search(r'(\d+)', str(text))
    if match:
        return int(match.group(1))
    return None

def run_cleaning_pipeline():
    print("🚀 Bắt đầu quá trình Data Cleaning...")
    
    # 1. Đọc dữ liệu thô
    print("Đọc dữ liệu từ raw_listings...")
    df = pd.read_sql("SELECT * FROM raw_listings", engine)
    print(f"Tổng số bản ghi thô: {len(df)}")
    
    # 2. Làm sạch
    print("Tiến hành làm sạch (Cleaning)...")
    df['price_vnd'] = df['price_raw'].apply(clean_price)
    df['area_m2'] = df['area_raw'].apply(clean_area)
    df['district_normalized'] = df['district'].apply(clean_district)
    
    df['bedrooms_clean'] = df['bedrooms'].apply(clean_integer)
    df['bathrooms_clean'] = df['bathrooms'].apply(clean_integer)
    
    df['has_garage'] = df['garage'].apply(lambda x: True if pd.notna(x) and ('xe' in str(x).lower() or 'gara' in str(x).lower()) else False)
    df['is_frontage'] = df['frontage_m'].apply(lambda x: True if pd.notna(x) and str(x).strip() != '' else False)
    
    # Tính price_per_sqm nếu chưa có
    df['price_per_sqm_calc'] = df.apply(
        lambda row: row['price_vnd'] / row['area_m2'] if pd.notna(row['price_vnd']) and pd.notna(row['area_m2']) and row['area_m2'] > 0 else None, 
        axis=1
    )
    
    # 3. Chuẩn bị DataFrame cho cleaned_listings
    cleaned_df = df[[
        'source_listing_id', 'title', 'price_vnd', 'area_m2', 
        'district_normalized', 'bedrooms_clean', 'bathrooms_clean', 
        'has_garage', 'is_frontage', 'scraped_at'
    ]].copy()
    
    cleaned_df = cleaned_df.rename(columns={
        'bedrooms_clean': 'bedrooms',
        'bathrooms_clean': 'bathrooms'
    })
    
    # 4. Lưu vào Database (TRUNCATE bảng cũ để thay thế hoàn toàn hoặc UPSERT)
    print("Lưu vào bảng cleaned_listings...")
    try:
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE cleaned_listings CASCADE"))
    except Exception as e:
        print(f"Lỗi khi TRUNCATE: {e}")
        
    cleaned_df.to_sql('cleaned_listings', engine, if_exists='append', index=False)
    
    # 5. Lưu Data Mart
    print("Lưu vào bảng listings_mart...")
    mart_df = df[[
        'source_listing_id', 'price_vnd', 'area_m2', 'price_per_sqm_calc',
        'district_normalized', 'property_type', 'scraped_at'
    ]].copy()
    
    mart_df = mart_df.rename(columns={'price_per_sqm_calc': 'price_per_sqm'})
    
    try:
        with engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE listings_mart CASCADE"))
    except Exception as e:
        print(f"Lỗi khi TRUNCATE: {e}")
        
    mart_df.to_sql('listings_mart', engine, if_exists='append', index=False)
    
    print("✅ Cập nhật Data Pipeline thành công!")

if __name__ == "__main__":
    run_cleaning_pipeline()
