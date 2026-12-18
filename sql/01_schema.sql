-- ============================================================================
-- India Commerce Intelligence 360 - MySQL Relational Schema (3NF)
-- Database: india_commerce_intelligence
-- Note: Based on synthetic Kaggle dataset (2024-2026) normalized into 7 tables.
-- ============================================================================

CREATE DATABASE IF NOT EXISTS india_commerce_intelligence
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE india_commerce_intelligence;

-- Drop child tables first if re-running setup cleanly
DROP TABLE IF EXISTS returns;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS sellers;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS geography;

-- 1. Geography Dimension (32 Indian cities -> 18 states -> 5 regions)
CREATE TABLE geography (
    geography_id INT NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL,
    city_tier VARCHAR(20) NOT NULL,
    PRIMARY KEY (geography_id),
    UNIQUE KEY uq_geography_city (city),
    INDEX idx_geo_state_region (state, region),
    INDEX idx_geo_tier (city_tier)
) ENGINE=InnoDB;

-- 2. Customers Dimension
CREATE TABLE customers (
    customer_id VARCHAR(20) NOT NULL,
    gender VARCHAR(20) NOT NULL,
    age TINYINT UNSIGNED NOT NULL,
    age_group VARCHAR(15) NOT NULL,
    geography_id INT NOT NULL,
    signup_date DATE NOT NULL,
    is_plus_member BOOLEAN NOT NULL,
    PRIMARY KEY (customer_id),
    CONSTRAINT fk_customers_geography
        FOREIGN KEY (geography_id) REFERENCES geography (geography_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_cust_geo (geography_id),
    INDEX idx_cust_plus (is_plus_member),
    INDEX idx_cust_signup (signup_date)
) ENGINE=InnoDB;

-- 3. Sellers Dimension
CREATE TABLE sellers (
    seller_id VARCHAR(20) NOT NULL,
    seller_rating DECIMAL(3,2) NOT NULL,
    PRIMARY KEY (seller_id),
    INDEX idx_seller_rating (seller_rating)
) ENGINE=InnoDB;

-- 4. Products Dimension
CREATE TABLE products (
    product_id VARCHAR(20) NOT NULL,
    category VARCHAR(100) NOT NULL,
    sub_category VARCHAR(100) NOT NULL,
    brand VARCHAR(100) NOT NULL,
    is_size_based BOOLEAN NOT NULL,
    mrp DECIMAL(12,2) NOT NULL,
    product_avg_rating DECIMAL(3,2) NOT NULL,
    product_rating_count INT NOT NULL,
    seller_id VARCHAR(20) NOT NULL,
    fulfilled_by VARCHAR(50) NOT NULL,
    PRIMARY KEY (product_id),
    CONSTRAINT fk_products_seller
        FOREIGN KEY (seller_id) REFERENCES sellers (seller_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_prod_category (category, sub_category),
    INDEX idx_prod_brand (brand),
    INDEX idx_prod_seller (seller_id),
    INDEX idx_prod_fulfilled (fulfilled_by)
) ENGINE=InnoDB;

-- 5. Orders Fact Table (Order Header Grain)
CREATE TABLE orders (
    order_id VARCHAR(25) NOT NULL,
    order_datetime DATETIME NOT NULL,
    customer_id VARCHAR(20) NOT NULL,
    sale_event VARCHAR(100) NULL,
    sale_event_clean VARCHAR(100) NOT NULL,
    device VARCHAR(50) NOT NULL,
    payment_method VARCHAR(50) NOT NULL,
    coupon_used BOOLEAN NOT NULL,
    coupon_discount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    shipping_fee DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    cod_fee DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    items_count TINYINT UNSIGNED NOT NULL,
    order_value DECIMAL(14,2) NOT NULL,
    amount_paid DECIMAL(14,2) NOT NULL,
    courier_partner VARCHAR(50) NOT NULL,
    promised_delivery_days TINYINT UNSIGNED NOT NULL,
    shipped_datetime DATETIME NULL,
    delivered_datetime DATETIME NULL,
    actual_delivery_days SMALLINT NULL,
    is_late_delivery TINYINT NULL,
    delivery_delay_days SMALLINT NULL,
    order_status VARCHAR(50) NOT NULL,
    cancel_reason VARCHAR(150) NULL,
    PRIMARY KEY (order_id),
    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_orders_datetime (order_datetime),
    INDEX idx_orders_customer (customer_id),
    INDEX idx_orders_status (order_status),
    INDEX idx_orders_payment (payment_method),
    INDEX idx_orders_sale_event (sale_event_clean),
    INDEX idx_orders_courier (courier_partner)
) ENGINE=InnoDB;

-- 6. Order Items Fact Table (Line-Item Grain)
CREATE TABLE order_items (
    order_id VARCHAR(25) NOT NULL,
    order_item_id TINYINT UNSIGNED NOT NULL,
    product_id VARCHAR(20) NOT NULL,
    quantity SMALLINT UNSIGNED NOT NULL,
    discount_pct DECIMAL(6,2) NOT NULL,
    discount_band VARCHAR(30) NOT NULL,
    selling_price DECIMAL(12,2) NOT NULL,
    item_total DECIMAL(14,2) NOT NULL,
    item_discount_amount DECIMAL(14,2) NOT NULL,
    item_status VARCHAR(30) NOT NULL,
    is_returned BOOLEAN NOT NULL,
    review_rating TINYINT NULL,
    gross_delivered_value DECIMAL(14,2) NOT NULL,
    net_realized_item_value DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (order_id, order_item_id),
    CONSTRAINT fk_items_order
        FOREIGN KEY (order_id) REFERENCES orders (order_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_items_product
        FOREIGN KEY (product_id) REFERENCES products (product_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_items_product (product_id),
    INDEX idx_items_status (item_status),
    INDEX idx_items_returned (is_returned),
    INDEX idx_items_discount_band (discount_band)
) ENGINE=InnoDB;

-- 7. Returns Fact Table (Return Transaction Grain)
CREATE TABLE returns (
    return_id VARCHAR(25) NOT NULL,
    order_id VARCHAR(25) NOT NULL,
    order_item_id TINYINT UNSIGNED NOT NULL,
    return_requested_date DATE NOT NULL,
    days_to_return SMALLINT NOT NULL,
    return_reason VARCHAR(100) NOT NULL,
    return_status VARCHAR(30) NOT NULL,
    refund_mode VARCHAR(50) NOT NULL,
    refund_amount DECIMAL(12,2) NOT NULL,
    refund_days SMALLINT NULL,
    PRIMARY KEY (return_id),
    UNIQUE KEY uq_returns_order_item (order_id, order_item_id),
    CONSTRAINT fk_returns_order_item
        FOREIGN KEY (order_id, order_item_id) REFERENCES order_items (order_id, order_item_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    INDEX idx_returns_reason (return_reason),
    INDEX idx_returns_status (return_status),
    INDEX idx_returns_date (return_requested_date)
) ENGINE=InnoDB;
