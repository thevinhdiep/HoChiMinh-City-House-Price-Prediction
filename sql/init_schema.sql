-- Task 1: Khởi tạo Database Schema cho Project 2 (PostgreSQL)

-- 1. BẢNG RAW DATA (Dữ liệu thô cào từ Web)
CREATE TABLE IF NOT EXISTS raw_listings (
    id SERIAL PRIMARY KEY,
    source_listing_id VARCHAR(100) NOT NULL, -- Định danh gốc từ trang web
    title TEXT,                              -- 1. Tiêu đề
    price_raw VARCHAR(50),                   -- 2. Giá nguyên bản (VD: "3.5 tỷ")
    area_raw VARCHAR(50),                    -- 3. Diện tích (VD: "60 m2")
    price_per_sqm VARCHAR(50),               -- 4. Giá trên m2 (nếu web có sẵn)
    address VARCHAR(255),                    -- 5. Địa chỉ đầy đủ
    district VARCHAR(100),                   -- 6. Quận/Huyện (VD: "Q.7")
    posted_date VARCHAR(50),                 -- 7. Ngày đăng
    bedrooms VARCHAR(20),                    -- 8. Số phòng ngủ
    bathrooms VARCHAR(20),                   -- 9. Số phòng tắm/vệ sinh (gộp chung)
    floors VARCHAR(20),                      -- 10. Số tầng
    garage VARCHAR(50),                      -- 11. Chỗ để xe
    dimensions VARCHAR(50),                  -- 12. Kích thước (dài x rộng)
    frontage_m VARCHAR(50),                  -- 13. Chiều rộng mặt tiền
    access_road_m VARCHAR(50),               -- 14. Đường vào (chiều rộng hẻm)
    property_type VARCHAR(100),              -- 15. Loại BĐS
    source VARCHAR(50),                      -- Nguồn crawl (Batdongsan, Nhatot...)
    description TEXT,                        -- Mô tả chi tiết
    source_url VARCHAR(500),                 -- URL bài đăng
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_scrape_instance UNIQUE (source, source_listing_id)
);

-- 2. BẢNG STAGING (Dữ liệu đã làm sạch cơ bản)
CREATE TABLE IF NOT EXISTS cleaned_listings (
    id SERIAL PRIMARY KEY,
    source_listing_id VARCHAR(100) NOT NULL,
    title TEXT,
    price_vnd BIGINT,                        -- Lưu số nguyên (Tiền Việt không cần số thập phân)
    area_m2 NUMERIC(10, 2),                  -- Diện tích có thể có số thập phân (VD: 60.5 m2)
    district_normalized VARCHAR(100),        -- Đã mapping chuẩn (VD: "Quận 7")
    bedrooms INT,
    bathrooms INT,
    has_garage BOOLEAN,
    is_frontage BOOLEAN,
    scraped_at TIMESTAMP
);

-- 3. BẢNG DATA MART (Dữ liệu chi tiết cho Machine Learning)
CREATE TABLE IF NOT EXISTS listings_mart (
    id SERIAL PRIMARY KEY,
    source_listing_id VARCHAR(100) NOT NULL,
    price_vnd BIGINT,
    area_m2 NUMERIC(10, 2),
    price_per_sqm NUMERIC(15, 2),            -- FEATURE QUAN TRỌNG NHẤT
    district_normalized VARCHAR(100),
    property_type VARCHAR(50),               -- Phân loại: Chung cư, Nhà hẻm, Nhà mặt tiền
    frontage_m NUMERIC(10, 2),
    access_road_m NUMERIC(10, 2),
    width_m NUMERIC(10, 2),
    length_m NUMERIC(10, 2),
    floors INT,
    bedrooms INT,
    bathrooms INT,
    floors_missing BOOLEAN,
    bedrooms_missing BOOLEAN,
    bathrooms_missing BOOLEAN,
    scraped_at TIMESTAMP
);

-- 4. VIEW TỔNG HỢP (Cho Dashboard và EDA)
CREATE OR REPLACE VIEW district_summary_view AS
SELECT 
    district_normalized,
    COUNT(source_listing_id) AS total_listings,
    ROUND(AVG(price_vnd), 0) AS avg_price_vnd,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY price_vnd) AS median_price_vnd, -- Median chống nhiễu từ nhà siêu giàu
    ROUND(AVG(price_per_sqm), 0) AS avg_price_per_sqm
FROM listings_mart
GROUP BY district_normalized;
