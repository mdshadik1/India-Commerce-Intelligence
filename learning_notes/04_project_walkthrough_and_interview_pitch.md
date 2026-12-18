# Learning Notes 04: Complete Project Walkthrough & Interview Pitch

---

## 1. Complete Project Walkthrough (Start to Finish)

1. **Authenticity & Provenance Check:**  
   Inspected Kaggle source `abirambharathisa/india-e-commerce-orders-and-returns-2024-2026` (CC0 Public Domain) and documented upfront that it is **synthetic** Indian marketplace data (`165,157` rows, Jan 2024 – Sep 2026).
2. **Raw Preservation & Reproducible Sampling:**  
   Downloaded original CSV into `data/raw/` without modifying it. Used `RANDOM_SEED = 42` to sample **54,519 complete `order_id`s** totaling **exactly 100,000 line items**, preserving multi-item order math (`SUM(item_total) == order_value`).
3. **Python Cleaning & Feature Engineering:**  
   Verified `0` exact duplicates, `0` composite-key duplicates, and `0` arithmetic/relational errors. Parsed 5 datetime columns, used nullable `Int64`, kept structural `NULL`s intact, and engineered 15 analytical columns (without fabricating missing COGS/profit).
4. **Exploratory Data Analysis & Visualization:**  
   Separated order-level (`54,519` rows) and item-level (`100,000` rows) aggregations to produce `reports/eda_summary.json` and 6 clean PNG charts (`reports/figures/`).
5. **MySQL Relational Modeling & SQL Analytics:**  
   Verified 3NF functional dependencies, normalized data into 7 InnoDB tables (`geography`, `customers`, `sellers`, `products`, `orders`, `order_items`, `returns`), created 4 analytical views, and authored 27 SQL queries covering joins, CTEs, subqueries, and window functions.
6. **Tableau Deliverables:**  
   Exported 5 grain-safe CSV datasets (`data/tableau_exports/`) and documented 4 complete dashboard blueprints (`Executive`, `Product`, `Returns`, `Regional & Operations`).

---

## 2. Resume-Ready Project Description (Copy-Paste Ready)

**India Commerce Intelligence 360 | End-to-End E-commerce Analytics (Python, MySQL, Tableau)**
- Engineered a modular Python ETL & EDA pipeline processing **100,000 order-item records (54,519 complete orders)** from a synthetic Indian e-commerce dataset (`2024–2026`) with automated data-quality validation and logging.
- Normalized flat transactional data into a **7-table 3NF MySQL schema** with Primary/Foreign Keys, composite keys, indexes, 4 views, and **27 analytical SQL queries** (CTEs, window functions, MoM growth, Pareto share, and rolling averages).
- Designed **4 Tableau dashboard blueprints** backed by grain-safe CSV exports covering Executive KPIs (`₹33.95 Cr` gross order value, `₹6,228` AOV), Product Intelligence, Returns (`12.54%` item return rate, `₹2.58 Cr` approved refunds), and Regional Delivery SLAs (`24.44%` late rate).
- Surfaced actionable findings: `Mobiles` & `Electronics` drove **76.0%** of revenue while `Fashion` & `Footwear` drove **63.1%** of returns; deep `60%+` discounts showed a **41.27%** return rate; `COD` drove **100% of RTO orders**; and `Tier 3` cities experienced a **35.56%** late delivery rate.

---

## 3. Two-Minute Interview Explanation (Memorize Structure, Speak Naturally)

> "I built **India Commerce Intelligence 360**, an end-to-end Data Analytics project analyzing **100,000 item records across 54,519 Indian e-commerce orders** using Python, MySQL, and Tableau. First, I verified the dataset's provenance—it's a synthetic Kaggle dataset simulating an Indian marketplace from 2024 to 2026—and preserved the raw 165,157-row CSV untouched while sampling 100,000 items by complete `order_id` so multi-item order totals never broke.
>
> In **Python**, I built a reusable ETL pipeline that validated zero duplicate keys and zero pricing mismatches, handled structural nulls carefully—for instance, `4,312` missing shipping timestamps matched exact cancellations—and engineered time, discount-tier, and net realized revenue metrics without inventing unavailable profit or cost data.
>
> In **MySQL**, I normalized the data into 7 relational tables in 3rd Normal Form and wrote 27 business queries using CTEs, `LEFT JOIN`s, and window functions like `DENSE_RANK` and `LAG` for Month-over-Month trends. Finally, I exported grain-safe CSVs and designed 4 **Tableau** dashboards.
>
> Three headline insights stood out: first, `Mobiles` and `Electronics` generated **76% of gross revenue**, whereas `Fashion` and `Footwear` generated under 7% of revenue but **63% of all returns** (`21.7%–25.3%` return rates). Second, return rates jumped from **3.0%** at zero discount to **41.3%** at 60%+ discounts, and **Cash on Delivery caused 100% of RTO losses**. Third, **Tier 3 cities suffered a 35.6% late delivery rate** versus 20.9% in Tier 2—giving operations clear levers on COD nudges, sizing guides, and Tier 3 courier SLAs."

---

## 4. Five-Minute Detailed Project Explanation

1. **Minute 1 — Context & Data Integrity:**  
   Explain the business goal (visibility across sales, product mix, return leakage, and last-mile delivery SLA), the synthetic Kaggle source (`CC0`), raw preservation in `data/raw/`, and why order-intact sampling (`54,519` orders = `100,000` items, `seed=42`) protects financial reconciliation.
2. **Minute 2 — Python ETL & Quality Validation:**  
   Walk through `src/data_loading`, `src/cleaning`, and `src/analysis`. Mention chunked loading, nullable `Int64`, 10 automated consistency checks (`0` errors), and why structural `NULL`s (`cancel_reason`, `return_id`, `refund_days`) must be understood rather than blindly dropped. Also explain why you refused to fabricate COGS/profit.
3. **Minute 3 — MySQL 3NF Modeling & SQL Highlights:**  
   Describe the 7 tables (`geography`, `customers`, `sellers`, `products`, `orders`, `order_items`, `returns`), composite PK `(order_id, order_item_id)`, `LEFT JOIN` for denominator preservation, multi-CTE grain isolation (`Q18`), and window functions (`Q21` MoM + running total, `Q23` Top 3 per category, `Q25` Pareto).
4. **Minute 4 — Tableau Architecture & Grain Separation:**  
   Explain the 4 dashboards (`Executive`, `Product`, `Returns`, `Regional & Operations`) and how separating `tableau_orders_summary.csv` from `tableau_order_items_detail.csv` prevents double-counting `order_value`.
5. **Minute 5 — Business Insights & Impact:**  
   Present the top 4 recommendations: (1) apparel fit badges & exchange-first flows to curb `63.1%` fashion return share; (2) auditing `60%+` clearance discounts (`41.27%` return rate); (3) OTP/UPI incentives to cut `4.53%` COD RTOs; (4) Tier 3 courier SLA calibration (`35.56%` late rate) and Marketplace Warehouse onboarding (`11.75%` vs `13.13%` return rate).

---

*Next Step: Practice all [50 Interview Q&As](../reports/interview_questions.md) out loud!*
