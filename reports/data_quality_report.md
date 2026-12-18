# Data Quality Report — India Commerce Intelligence 360

## 1. Dataset Provenance & Authenticity
- **Source:** Kaggle — `abirambharathisa/india-e-commerce-orders-and-returns-2024-2026`
- **Author:** Abiram Bharathi S.A.
- **License:** CC0: Public Domain
- **Authenticity Classification:** **Verified Synthetic Dataset** (simulates a fictional Indian online marketplace modeled after Indian e-commerce patterns such as festive spikes, Cash on Delivery RTOs, and category-level return rates).
- **Preservation Policy:** Original file `data/raw/india_ecommerce_orders_returns.csv` is stored untouched and never overwritten.

---

## 2. Row & Order Counts (Original vs Working Dataset)

| Metric | Raw Dataset | Working Dataset | Selection Method |
|---|---:|---:|---|
| Item-Level Rows | 165,157 | 100,000 | Order-intact deterministic sample (`RANDOM_SEED = 42`) |
| Unique Orders (`order_id`) | 90,000 | 54,519 | Selected complete orders until cumulative items hit 100,000 |
| Unique Customers (`customer_id`) | 19,892 | 16,861 | Preserved naturally from selected orders |
| Unique Products (`product_id`) | 1,799 | 1,798 | Preserved naturally from selected orders |
| Unique Sellers (`seller_id`) | 397 | 397 | 100% of sellers represented |
| Columns (Raw → Cleaned) | 56 | 71 | Added 15 engineered analytical columns |
| Exact Duplicate Rows | 0 | 0 | Verified |
| Duplicate `(order_id, order_item_id)` | 0 | 0 | Composite primary key 100% unique |

> **Why Order-Intact Sampling?** An order contains 1 to 5 line items (`items_count`). Sampling by `order_id` rather than individual rows ensures that `SUM(item_total) == order_value` and `COUNT(*) == items_count` remain 100% mathematically consistent for every order.

---

## 3. Missing Value Analysis (Working Dataset: 100,000 Rows)

All missing values in this dataset are **structurally meaningful (Missing Not At Random / Conditional)** rather than corrupt data:

| Column(s) | Missing Count | Missing % | Structural Reason | Cleaning Action |
|---|---:|---:|---|---|
| `sale_event` | 78,008 | 78.01% | Orders placed on regular non-sale days | Preserved `NULL` in `sale_event`; created `sale_event_clean` = `'Regular / Non-Sale Day'` |
| `shipped_datetime` | 4,312 | 4.31% | Exact match with `item_status == 'Cancelled'` (4,312 items cancelled before dispatch) | Left as `NaT` / `NULL` (valid operational state) |
| `delivered_datetime`, `actual_delivery_days`, `is_late_delivery` | 5,394 | 5.39% | Exact sum of `Cancelled` (4,312) + `RTO` (1,082) = 5,394 undelivered items | Left as `NaT` / `NULL`; cast integer flags to nullable `Int64` |
| `cancel_reason` | 95,688 | 95.69% | Populated **only** for the 4,312 cancelled items | Preserved `NULL` for non-cancelled orders |
| `review_rating` | 69,761 | 69.76% | Optional post-purchase customer review (30,239 items reviewed) | Cast to nullable `Int64`; preserved `NULL` |
| `return_id`, `return_requested_date`, `days_to_return`, `return_reason`, `return_status`, `refund_mode`, `refund_amount` | 87,464 | 87.46% | Populated **only** for the 12,536 returned items (`is_returned == True`) | Normalized into a dedicated `returns` table |
| `refund_days` | 88,114 | 88.11% | `87,464` non-returns + `650` **Rejected** returns (no refund issued) | Preserved `NULL`; separated approved vs rejected returns in KPIs |

---

## 4. Relational & Financial Consistency Checks (All Passed = 0 Errors)

| Validation Check | Mismatches Found |
|---|---:|
| Age outside `[15, 100]` range (`age` range is 18–70) | 0 |
| Non-positive `quantity`, `mrp`, `selling_price`, or `item_total` | 0 |
| `selling_price > mrp` | 0 |
| `selling_price * quantity != item_total` (tolerance 0.01) | 0 |
| `order_value != SUM(item_total)` per `order_id` | 0 |
| `items_count != COUNT(order_item_id)` per `order_id` | 0 |
| `is_returned != return_id.notna()` | 0 |
| Cancelled items having a `shipped_datetime` | 0 |
| RTO items having a `delivered_datetime` | 0 |
| Attribute conflicts inside `customers`, `products`, `sellers`, `geography` | 0 |

---

## 5. Cleaning & Feature Engineering Operations Performed
1. Stripped leading/trailing whitespace across 19 text columns and normalized empty strings to `NaN`.
2. Parsed 5 timestamp/date columns (`order_datetime`, `signup_date`, `shipped_datetime`, `delivered_datetime`, `return_requested_date`) to `datetime64`.
3. Cast boolean columns and used pandas nullable `Int64` for `actual_delivery_days`, `is_late_delivery_flag`, `review_rating`, `days_to_return`, and `refund_days`.
4. Engineered supported analytical columns:
   - Time features (`order_date`, `order_year`, `order_month`, `order_year_month`, `order_quarter`, `order_day_of_week`, `order_hour`)
   - Customer & discount segments (`age_group`, `discount_band`, `unit_discount_amount`, `item_discount_amount`)
   - Logistics & financial realization (`delivery_delay_days`, `gross_delivered_value`, `approved_refund_amount`, `net_realized_item_value`)
5. Normalized the flat dataset into 7 relational 3NF tables (`geography`, `customers`, `sellers`, `products`, `orders`, `order_items`, `returns`).

---

## 6. Known Data Limitations (Must Disclose in Interviews)
1. **Synthetic Origin:** Data is simulated, not real enterprise logs; trends reflect the dataset author's simulation assumptions.
2. **No Cost / COGS Data:** Wholesale cost, marketplace commission, and shipping cost incurred by the platform are absent, so **profit and gross margin cannot be calculated** without fabrication.
3. **Future-Dated Simulation Window:** Covers `2024-01-01` to `2026-09-30` (part of the simulated horizon extends beyond historical calendar quarters).
4. **No Inventory or Marketing Spend Data:** Stockouts, ad spend, and CAC/ROAS cannot be measured from this table alone.
