-- ============================================================================
-- India Commerce Intelligence 360 - Alternative SQL CSV Load Script
-- Note: Recommended approach is `python -m src.load_to_mysql` (uses .env).
-- If loading directly via MySQL CLI with local_infile=1, update the file path
-- below to your local project path and run after `01_schema.sql`.
-- ============================================================================

USE india_commerce_intelligence;

SET GLOBAL local_infile = 1;
SET FOREIGN_KEY_CHECKS = 0;

LOAD DATA LOCAL INFILE 'data/processed/mysql_tables/geography.csv'
INTO TABLE geography
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'data/processed/mysql_tables/customers.csv'
INTO TABLE customers
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(customer_id, gender, age, age_group, geography_id, signup_date, @is_plus)
SET is_plus_member = (@is_plus = 'True' OR @is_plus = '1');

LOAD DATA LOCAL INFILE 'data/processed/mysql_tables/sellers.csv'
INTO TABLE sellers
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'data/processed/mysql_tables/products.csv'
INTO TABLE products
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(product_id, category, sub_category, brand, @is_size, mrp, product_avg_rating, product_rating_count, seller_id, fulfilled_by)
SET is_size_based = (@is_size = 'True' OR @is_size = '1');

LOAD DATA LOCAL INFILE 'data/processed/mysql_tables/orders.csv'
INTO TABLE orders
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(order_id, order_datetime, customer_id, @sale_event, sale_event_clean, device, payment_method,
 @coupon_used, coupon_discount, shipping_fee, cod_fee, items_count, order_value, amount_paid,
 courier_partner, promised_delivery_days, @shipped_dt, @delivered_dt, @actual_days,
 @is_late, @delay_days, order_status, @cancel_reason)
SET
    sale_event = NULLIF(@sale_event, ''),
    coupon_used = (@coupon_used = 'True' OR @coupon_used = '1'),
    shipped_datetime = NULLIF(@shipped_dt, ''),
    delivered_datetime = NULLIF(@delivered_dt, ''),
    actual_delivery_days = NULLIF(@actual_days, ''),
    is_late_delivery = NULLIF(@is_late, ''),
    delivery_delay_days = NULLIF(@delay_days, ''),
    cancel_reason = NULLIF(@cancel_reason, '');

LOAD DATA LOCAL INFILE 'data/processed/mysql_tables/order_items.csv'
INTO TABLE order_items
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(order_id, order_item_id, product_id, quantity, discount_pct, discount_band, selling_price,
 item_total, item_discount_amount, item_status, @is_ret, @review_rat,
 gross_delivered_value, net_realized_item_value)
SET
    is_returned = (@is_ret = 'True' OR @is_ret = '1'),
    review_rating = NULLIF(@review_rat, '');

LOAD DATA LOCAL INFILE 'data/processed/mysql_tables/returns.csv'
INTO TABLE returns
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(return_id, order_id, order_item_id, return_requested_date, days_to_return,
 return_reason, return_status, refund_mode, refund_amount, @ref_days)
SET refund_days = NULLIF(@ref_days, '');

SET FOREIGN_KEY_CHECKS = 1;
