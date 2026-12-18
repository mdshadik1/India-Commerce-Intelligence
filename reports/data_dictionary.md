# Data Dictionary — India Commerce Intelligence 360

This document describes every column in:
1. The raw dataset (`data/raw/india_ecommerce_orders_returns.csv`)
2. The cleaned working dataset (`data/processed/india_commerce_working_cleaned.csv`)
3. The 7 normalized MySQL tables (`sql/01_schema.sql`)

---

## 1. Raw Dataset Columns (56 Original Columns)

| # | Column Name | Data Type | Grain | Description | Missing Values (Working 100k) |
|---:|---|---|---|---|---:|
| 1 | `order_id` | string | Order | Unique identifier for each customer order (e.g., `OD100000001`) | 0 |
| 2 | `order_item_id` | int | Order Item | Line-item sequence number within an order (`1` to `5`) | 0 |
| 3 | `order_datetime` | datetime | Order | Timestamp when the order was placed | 0 |
| 4 | `customer_id` | string | Customer | Unique customer identifier (e.g., `C015511`) | 0 |
| 5 | `gender` | string | Customer | Customer gender (`Male`, `Female`) | 0 |
| 6 | `age` | int | Customer | Customer age in years (`18`–`70`) | 0 |
| 7 | `city` | string | Geography | Customer delivery city (32 Indian cities) | 0 |
| 8 | `state` | string | Geography | Indian state/UT corresponding to `city` (18 states) | 0 |
| 9 | `region` | string | Geography | Macro-region (`South`, `West`, `North`, `East`, `Central`, `North-East`) | 0 |
| 10 | `city_tier` | string | Geography | City classification (`Tier 1`, `Tier 2`, `Tier 3`) | 0 |
| 11 | `signup_date` | date | Customer | Date customer registered on the marketplace | 0 |
| 12 | `is_plus_member` | bool | Customer | Loyalty/Plus membership indicator (`True`/`False`) | 0 |
| 13 | `sale_event` | string | Order | Named sale event (e.g., `Diwali Sale`), or `NULL` on regular days | 78,008 |
| 14 | `device` | string | Order | Platform used (`Android App`, `iOS App`, `Mobile Web`, `Desktop`) | 0 |
| 15 | `payment_method` | string | Order | Checkout method (`UPI`, `Cash on Delivery`, `Credit Card`, `Debit Card`, `Wallet`, `Pay Later`, `EMI`) | 0 |
| 16 | `coupon_used` | bool | Order | Whether a coupon code was applied | 0 |
| 17 | `coupon_discount` | float | Order | Order-level coupon discount in INR (`0.0` if none) | 0 |
| 18 | `shipping_fee` | float | Order | Shipping fee charged to customer in INR (`0.0` or `40.0`) | 0 |
| 19 | `cod_fee` | float | Order | Cash on Delivery handling fee in INR (`0.0` or `10.0`) | 0 |
| 20 | `items_count` | int | Order | Total number of line items in the order (`1`–`5`) | 0 |
| 21 | `order_value` | float | Order | Sum of `item_total` across all items in the order (INR) | 0 |
| 22 | `amount_paid` | float | Order | Final payable amount (`order_value - coupon_discount + shipping_fee + cod_fee`) | 0 |
| 23 | `product_id` | string | Product | Unique product identifier (`P00001`+) | 0 |
| 24 | `category` | string | Product | Top-level product category (13 categories) | 0 |
| 25 | `sub_category` | string | Product | Detailed product sub-category | 0 |
| 26 | `brand` | string | Product | Fictional brand name | 0 |
| 27 | `is_size_based` | bool | Product | Whether product sizing applies (e.g., apparel, footwear) | 0 |
| 28 | `product_avg_rating` | float | Product | Catalog average rating of product (`1.0`–`5.0`) | 0 |
| 29 | `product_rating_count` | int | Product | Number of catalog ratings for the product | 0 |
| 30 | `seller_id` | string | Seller | Unique merchant identifier (`S0001`+) | 0 |
| 31 | `seller_rating` | float | Seller | Merchant rating (`1.0`–`5.0`) | 0 |
| 32 | `fulfilled_by` | string | Product | Fulfillment mode (`Marketplace Warehouse` or `Seller`) | 0 |
| 33 | `quantity` | int | Order Item | Units purchased for this line item (`1`–`3`) | 0 |
| 34 | `mrp` | float | Product | Maximum Retail Price per unit in INR | 0 |
| 35 | `discount_pct` | float | Order Item | Percentage discount from MRP (`0.0`+) | 0 |
| 36 | `selling_price` | float | Order Item | Discounted price per unit in INR | 0 |
| 37 | `item_total` | float | Order Item | `selling_price * quantity` in INR | 0 |
| 38 | `courier_partner` | string | Order | Logistics partner (`Courier A`, `Courier B`, `Courier C`, `In-house Logistics`) | 0 |
| 39 | `promised_delivery_days` | int | Order | Promised delivery SLA in days | 0 |
| 40 | `shipped_datetime` | datetime | Order | Dispatch timestamp (`NULL` if cancelled before shipping) | 4,312 |
| 41 | `delivered_datetime` | datetime | Order | Delivery timestamp (`NULL` if cancelled or RTO) | 5,394 |
| 42 | `actual_delivery_days` | Int64 | Order | Actual delivery days (`NULL` if undelivered) | 5,394 |
| 43 | `is_late_delivery` | Int64 | Order | `1` if actual > promised days, `0` otherwise (`NULL` if undelivered) | 5,394 |
| 44 | `order_status` | string | Order | Final order status (`Delivered`, `Partially Returned`, `Returned`, `Cancelled`, `RTO (Returned to Origin)`) | 0 |
| 45 | `cancel_reason` | string | Order | Reason for cancellation (`NULL` unless `Cancelled`) | 95,688 |
| 46 | `item_status` | string | Order Item | Final item status (`Delivered`, `Returned`, `Cancelled`, `RTO`) | 0 |
| 47 | `is_returned` | bool | Order Item | `True` if item was returned, `False` otherwise | 0 |
| 48 | `review_rating` | Int64 | Order Item | Customer rating for this line item (`1`–`5`, optional) | 69,761 |
| 49 | `return_id` | string | Return | Unique return identifier (`RT...`, `NULL` if not returned) | 87,464 |
| 50 | `return_requested_date` | date | Return | Date customer requested return | 87,464 |
| 51 | `days_to_return` | Int64 | Return | Days between delivery and return request | 87,464 |
| 52 | `return_reason` | string | Return | Customer return reason | 87,464 |
| 53 | `return_status` | string | Return | `Approved` or `Rejected` | 87,464 |
| 54 | `refund_mode` | string | Return | `Original Payment Method`, `Bank Transfer`, or `Store Credit` | 87,464 |
| 55 | `refund_amount` | float | Return | Refunded amount in INR (`0.0` when rejected) | 87,464 |
| 56 | `refund_days` | Int64 | Return | Days to process refund (`NULL` when rejected or not returned) | 88,114 |

---

## 2. Engineered Analytical Columns (15 Added Columns)

| Column Name | Formula / Definition | Purpose |
|---|---|---|
| `is_late_delivery_flag` | Nullable `Int64` version of `is_late_delivery` | Clean integer SLA aggregation |
| `sale_event_clean` | `sale_event` filled with `'Regular / Non-Sale Day'` | Allows non-null grouping in SQL & Tableau |
| `is_sale_event_order` | `sale_event.notna()` | Binary flag comparing sale vs regular orders |
| `order_date`, `order_year`, `order_month`, `order_year_month`, `order_quarter`, `order_day_of_week`, `order_hour` | Extracted from `order_datetime` | Time-series and seasonality slicing |
| `age_group` | Binned `age`: `18-24`, `25-34`, `35-44`, `45-54`, `55+` | Demographic segmentation |
| `unit_discount_amount`, `total_mrp_value`, `item_discount_amount` | `mrp - selling_price`, `mrp * quantity`, `total_mrp_value - item_total` | Discount depth in INR |
| `discount_band` | Binned `discount_pct`: `0% (No Discount)`, `1-20%`, `21-40%`, `41-60%`, `60%+` | Return-vs-discount correlation analysis |
| `is_cancelled`, `is_rto`, `is_fulfilled_successfully`, `is_approved_return` | Boolean status indicators | Fast conditional counting |
| `delivery_delay_days` | `actual_delivery_days - promised_delivery_days` | Measures SLA variance in days |
| `gross_delivered_value` | `item_total` where `item_status IN ('Delivered', 'Returned')`, else `0.0` | Excludes pre-delivery cancellations & RTO |
| `approved_refund_amount` | `refund_amount` where `return_status == 'Approved'`, else `0.0` | Measures actual refund outflow |
| `net_realized_item_value` | `gross_delivered_value - approved_refund_amount` | Net realized item revenue (not profit, since COGS is absent) |

---

## 3. Normalized MySQL Tables Summary (`sql/01_schema.sql`)

| Table | Primary Key | Foreign Keys | Rows (Working Dataset) |
|---|---|---|---:|
| `geography` | `geography_id` | — | 32 |
| `customers` | `customer_id` | `geography_id -> geography` | 16,861 |
| `sellers` | `seller_id` | — | 397 |
| `products` | `product_id` | `seller_id -> sellers` | 1,798 |
| `orders` | `order_id` | `customer_id -> customers` | 54,519 |
| `order_items` | `(order_id, order_item_id)` | `order_id -> orders`, `product_id -> products` | 100,000 |
| `returns` | `return_id` | `(order_id, order_item_id) -> order_items` | 12,536 |
