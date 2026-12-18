# SQL Explanations — India Commerce Intelligence 360

This guide explains the MySQL database design (`sql/01_schema.sql`), analytical views (`sql/02_views.sql`), and all **27 business analysis queries** (`sql/03_business_queries.sql`) in plain, interview-ready English.

---

## 1. Why We Normalized 1 Flat CSV into 7 Tables (3NF)

In the raw CSV, every row repeats customer city, state, brand, category, and order payment details. Repeating that data wastes storage and risks update anomalies. We verified functional dependencies in Python (`max nunique == 1`) and split the data into **3rd Normal Form (3NF)**:

1. **`geography`** (`geography_id` PK) — 32 cities, 18 states, 6 regions, 3 city tiers.
2. **`customers`** (`customer_id` PK, `geography_id` FK) — 16,861 unique customers.
3. **`sellers`** (`seller_id` PK) — 397 sellers and their ratings.
4. **`products`** (`product_id` PK, `seller_id` FK) — 1,798 products with category, sub-category, brand, MRP, and fulfillment mode.
5. **`orders`** (`order_id` PK, `customer_id` FK) — 54,519 order headers with payment method, shipping/COD fees, `order_value`, `amount_paid`, courier, and delivery timestamps.
6. **`order_items`** (`(order_id, order_item_id)` Composite PK; `order_id` FK, `product_id` FK) — 100,000 line items with `quantity`, `discount_pct`, `selling_price`, `item_total`, `is_returned`, and `net_realized_item_value`.
7. **`returns`** (`return_id` PK; `(order_id, order_item_id)` Composite FK) — 12,536 return requests with reason, approval status, refund mode, and refund amount.

---

## 2. Analytical Views (`sql/02_views.sql`)

- **`vw_orders_enriched`**: Joins `orders + customers + geography` at the **order grain** (54,519 rows). Safe for AOV, order counts, and regional revenue.
- **`vw_order_items_enriched`**: Joins `order_items + orders + customers + geography + products + sellers + LEFT JOIN returns` at the **item grain** (100,000 rows).
- **`vw_monthly_kpis`**: Pre-aggregates monthly orders, items, gross revenue, net revenue, and return rate.
- **`vw_category_scorecard`**: Pre-aggregates revenue, discount %, and return rate across all 13 product categories.

---

## 3. Query-by-Query Walkthrough (`sql/03_business_queries.sql`)

### Section A: SELECT, Filtering, GROUP BY & HAVING (Q1–Q6)
- **Q1 (Headline KPIs):** Uses `CASE WHEN oi.order_item_id = 1 THEN o.order_value ELSE 0 END` so order-level `order_value` is counted **only once per order** even when joining `order_items`.
- **Q2 (Order Status Distribution):** Uses `SUM(COUNT(*)) OVER ()` inside a `GROUP BY` to compute each order status's percentage share in one pass.
- **Q3 (High-Value EMI/Credit Orders):** Filters orders `> ₹50,000` paid by `EMI` or `Credit Card` and joins customer geography.
- **Q4 (High-Return Categories):** Uses `HAVING` (post-aggregation filter) to isolate categories exceeding a `15%` return rate (`Fashion - Women`, `Fashion - Men`, `Footwear`).
- **Q5 (Top 10 Sub-Categories):** Combines `HAVING COUNT(*) >= 500` (to avoid tiny-sample distortion) with `ORDER BY net_realized_revenue_inr DESC`.
- **Q6 (Cancellation Reasons):** Filters `order_status = 'Cancelled'` to quantify both lost order volume and lost gross order value by `cancel_reason`.

### Section B: INNER JOIN, LEFT JOIN & CASE Statements (Q7–Q13)
- **Q7 (State Scorecard) & Q8 (City Tier SLA):** Joins `orders -> customers -> geography` to measure orders, AOV, and late delivery % across all 18 states and 3 city tiers.
- **Q9 (Return Impact via `LEFT JOIN`):** Uses `LEFT JOIN returns` so items that were *never* returned stay in the denominator (`COUNT(*)`) when calculating category return rates!
- **Q10 (COD vs Digital Risk via `CASE`):** Groups 7 payment methods into `Cash on Delivery (COD)` vs `Prepaid / Digital` and exposes COD's `4.53%` RTO rate vs `0.00%` for prepaid methods.
- **Q11 (Discount Band Return Curve):** Uses `CASE` to bucket `discount_pct` into 5 tiers (`0%`, `1-20%`, `21-40%`, `41-60%`, `60%+`) and reveals return rates rising from `2.99%` to `41.27%`.
- **Q12 (Fulfillment Channel Comparison):** Compares `Marketplace Warehouse` vs `Seller` on late deliveries and returns.
- **Q13 (Plus Membership Behavior):** Compares order frequency, AOV, and average shipping fee between Plus members and regular customers.

### Section C: Subqueries & CTEs (Q14–Q20)
- **Q14 (Above-Category-Average Products):** Uses a CTE (`product_rev`) plus a **correlated subquery** comparing each product's revenue against its own category's average product revenue.
- **Q15 (High-Return Sellers):** Uses a **scalar subquery** in `HAVING` to flag sellers (`>= 200` items) whose return rate exceeds the overall platform return rate.
- **Q16 (Sale Event Comparison):** Uses a CTE (`sale_orders`) to compare `Regular / Non-Sale Day` against festive sales on discount depth and return rates.
- **Q17 (Return Reason Deep-Dive):** Summarizes `returns` in a CTE and uses a window total to compute `% share of returns` alongside refund cash outflow.
- **Q18 (Multi-CTE Executive Reconciliation):** Separates `order_kpis` and `item_kpis` into two independent CTEs and `CROSS JOIN`s them (each has 1 row) to guarantee zero grain mixing!
- **Q19 (Age Group × Device Matrix):** Cross-tabulates customer age brackets against shopping platforms (`Android App`, `iOS App`, `Mobile Web`, `Desktop`).
- **Q20 (Courier Partner SLA Scorecard):** Evaluates delivered orders across `Courier A`, `Courier B`, `Courier C`, and `In-house Logistics`, counting severe `2+ day` delays.

### Section D: Window Functions — Ranking, Running Totals & MoM Trends (Q21–Q27)
- **Q21 (Monthly Revenue, Running Total & MoM Growth %):** Uses `SUM(...) OVER (ORDER BY order_month)` for cumulative revenue and `LAG(...) OVER (ORDER BY order_month)` with `NULLIF(..., 0)` for safe Month-over-Month % growth.
- **Q22 (3-Month Moving Average):** Uses a window frame `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` to smooth out festive spikes and reveal underlying growth.
- **Q23 (Top 3 Products per Category):** Uses `DENSE_RANK() OVER (PARTITION BY category ORDER BY gross_revenue_inr DESC)` to rank products inside each category without losing ties.
- **Q24 (Top 2 Cities per Region):** Uses `ROW_NUMBER() OVER (PARTITION BY region ORDER BY gross_order_value_inr DESC)`.
- **Q25 (Pareto Category Revenue Share):** Uses running cumulative share `SUM(...) OVER (ORDER BY gross_item_revenue_inr DESC) / SUM(...) OVER ()` to show `Mobiles + Electronics = 76.00%`.
- **Q26 (MoM Return Rate Change):** Uses `LAG()` to measure percentage-point (`pp`) swings in monthly return rates (e.g., October festive spikes).
- **Q27 (Top 20 Customers by Spend):** Uses `RANK() OVER (ORDER BY total_gross_spend_inr DESC)` across customer-level aggregated spend.
