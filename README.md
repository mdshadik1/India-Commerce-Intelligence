# India Commerce Intelligence 360

An end-to-end Indian e-commerce analytics portfolio project built with **Python (Pandas, NumPy, Matplotlib, Seaborn)**, **MySQL (3NF Relational Schema, Views, 27 Analytical Queries)**, and **Tableau Dashboard Blueprints**. Designed to investigate marketplace revenue concentration, discount-driven return leakage, Cash-on-Delivery (COD) Return-to-Origin (RTO) risk, and city-tier delivery SLA gaps across **54,519 complete orders (100,000 order-item lines)**.

---

## 1. Business Problem & Objectives

Indian online marketplaces generate high gross merchandise value (GMV) during festive cycles, yet net realized revenue is eroded by **high apparel/footwear return rates**, **COD doorstep refusals (RTO)**, **pre-shipment cancellations**, and **Tier 3 last-mile delivery delays**.

**Project Objectives:**
1. Build a reproducible, memory-efficient Python ETL and data-quality pipeline that preserves the raw dataset untouched and samples complete `order_id`s without breaking multi-item order math.
2. Perform comprehensive Exploratory Data Analysis (EDA) and generate publication-ready visualizations across categories, discounts, payments, returns, and geography.
3. Normalize flat order-item transactions into a **3rd Normal Form (3NF) MySQL schema** (`india_commerce_intelligence`) with Primary Keys, Foreign Keys, indexes, analytical views, and 27 business SQL queries.
4. Export **5 grain-safe Tableau CSV datasets** and document **4 detailed Tableau dashboard blueprints**.
5. Provide complete documentation, data dictionary, data quality report, 50 interview Q&As, and beginner-friendly learning notes.

---

## 2. Dataset Source & Authenticity Disclosure

- **Dataset Name:** India E-commerce Orders & Returns 2024–2026
- **Kaggle Identifier:** `abirambharathisa/india-e-commerce-orders-and-returns-2024-2026`
- **Kaggle URL:** https://www.kaggle.com/datasets/abirambharathisa/india-e-commerce-orders-and-returns-2024-2026
- **Author:** Abiram Bharathi S.A. | **License:** CC0: Public Domain
- **Authenticity Disclosure (Important):** This is **synthetic Indian e-commerce data** simulating a fictional online marketplace from `2024-01-01` to `2026-09-30`. It models realistic Indian retail dynamics (festive sale surges, COD vs. UPI behavior, and category return patterns) for analytics practice and **does not represent real proprietary company transactions**.
- **Raw vs. Working Dataset:**
  - **Raw Preserved CSV (`data/raw/`):** `165,157` item rows across `90,000` orders (`56` columns). *(Excluded from Git via `.gitignore` due to size; downloadable via `src/data_loading/download_dataset.py`.)*
  - **Reproducible Working Sample:** **`54,519` complete orders / `100,000` item rows** (`RANDOM_SEED = 42`), selected at the whole-`order_id` grain so `SUM(item_total) == order_value` and `COUNT(*) == items_count` remain 100% intact.
- **Analytical Scope & Limitations:** Product cost (COGS), marketplace commission, and marketing spend are absent from the source dataset; therefore **profit, gross margin, and ROAS are intentionally omitted** rather than fabricated. Instead, net realization is tracked via `net_realized_item_value = gross_delivered_value - approved_refund_amount`.

---

## 3. Technology Stack

Verified directly from [requirements.txt](requirements.txt) and project scripts:

- **Python (`3.11`):** `pandas==3.1.2`, `numpy==2.4.6`, `matplotlib==3.11.2`, `seaborn==0.13.2`, `kagglehub==1.0.3`, `openpyxl==3.1.5`, `python-dotenv==1.2.4`, `mysql-connector-python==26.10.0`, `pytest==9.2.0`, `jupyter==1.1.1` / `nbformat==5.11.1`
- **MySQL (`8+`):** 7-table 3NF InnoDB relational schema, analytical views, CTEs, subqueries, and window functions (`RANK`, `DENSE_RANK`, `ROW_NUMBER`, `LAG`, running totals)
- **Tableau:** 4-dashboard architecture backed by grain-safe CSV exports (`orders` grain vs. `order_items` grain)

---

## 4. Project Architecture & Workflow

```text
KaggleHub Dataset (165,157 rows)
   └─▶ data/raw/ (preserved untouched; ignored in Git)
         └─▶ Python ETL (src/data_loading/ & src/cleaning/)
               ├─▶ Order-Intact Working Sample (54,519 orders / 100,000 items, seed=42)
               ├─▶ Validation & Feature Engineering (10 consistency checks = 0 errors)
               ├─▶ EDA & Charts (src/analysis/eda.py & src/visualization/charts.py)
               ├─▶ 7 Normalized 3NF CSVs (data/processed/mysql_tables/) ──▶ MySQL Scripts (sql/)
               └─▶ 5 Grain-Safe Tableau CSVs (data/tableau_exports/) ─────▶ 4 Dashboard Blueprints (dashboards/)
```

For the full Mermaid architecture diagram and design rationale, see [reports/project_architecture.md](reports/project_architecture.md).

---

## 5. Verified Headline KPIs (Working Sample: 54,519 Orders / 100,000 Items)

| KPI | Verified Value |
|---|---:|
| Complete Orders (`order_id`) | **54,519** |
| Order Item Lines / Total Units Sold | **100,000** lines / **130,761** units |
| Unique Customers / Products / Sellers | **16,861** / **1,798** / **397** |
| Geographic Coverage | **32** cities across **18** states & **6** regions |
| Gross Order Value (`order_value`) | **₹33,95,23,989** (`₹33.95 Cr`) |
| Total Amount Paid (`amount_paid`) | **₹33,78,00,924** (`₹33.78 Cr`) |
| Average Order Value (Gross / Paid) | **₹6,227.63** / **₹6,196.02** |
| Gross Delivered Item Value | **₹32,04,68,268** (`₹32.05 Cr`) |
| Approved Refunds | **₹2,58,03,420** (`₹2.58 Cr`) |
| Net Realized Item Revenue | **₹29,46,64,848** (`₹29.47 Cr`) |
| Item Return Rate (All Items / Delivered) | **12.54%** (`12,536` items) / **13.25%** |
| Cancellation Rate / RTO Rate | **4.31%** (`4,312` items) / **1.08%** (`1,082` items) |
| Avg Actual Delivery Days / Late Delivery Rate | **2.78 days** / **24.44%** |

---

## 6. Key Business Insights

1. **Revenue Concentration (`76.00%` in 2 Categories):** `Mobiles` (`₹15.28 Cr`, `44.99%`) and `Electronics` (`₹10.53 Cr`, `31.01%`) drive **76.00%** of gross item revenue while representing only `11.83%` of ordered items.
2. **Fashion & Footwear Drive `63.08%` of All Returns:** `Fashion - Women` (`25.26%` return rate), `Fashion - Men` (`22.53%`), and `Footwear` (`21.70%`) account for `7,908` of `12,536` returns despite contributing only `6.86%` of gross revenue. By contrast, `Grocery` has `0.00%` returns and `Books` has `2.37%`.
3. **Discount Depth Escalates Return Risk (`2.99%` → `41.27%`):** Return rates climb monotonically across discount bands—`2.99%` at `0%` discount, `5.88%` (`1–20%`), `10.73%` (`21–40%`), `19.91%` (`41–60%`), and **`41.27%`** at `60%+` off.
4. **Expectation & Sizing Gaps Dominate Return Reasons:** `Quality not as expected` (`19.36%`), `Size too small` (`15.56%`), and `Size too large` (`10.62%`) explain **`45.54%`** of all returns (`51.92%` when including `Colour different from image` at `6.38%`).
5. **COD Accounts for `100%` of RTO Losses:** `Cash on Delivery` (`24.01%` of orders) generated **all `593` RTO orders** (`4.53%` COD RTO rate, `₹42.25 lakh` gross order value) and a `15.05%` return rate, versus `0.00%` RTO and `11.79%` return rate for `UPI` (`49.51%` of orders).
6. **October Festive Surge & Return Wave:** October peaks in both `2024-10` (`₹1.81 Cr`, `2,629` orders, `15.85%` return rate) and `2025-10` (`₹1.77 Cr`, `2,826` orders, `15.04%` return rate), while `Diwali Sale` posts the highest event AOV (`₹6,883.02`).
7. **Tier 3 Logistics Bottleneck:** `Tier 3` cities average `5.29` delivery days with a **`35.56%` late delivery rate** (versus `1.99` days / `23.40%` in Tier 1 and `3.05` days / `20.91%` in Tier 2), led by `Uttarakhand` (`35.49%` late, `16.08%` return rate) and `Jharkhand` (`35.44%` late, `15.49%` return rate).
8. **Marketplace Warehouse Advantage:** `Marketplace Warehouse` fulfillment achieves lower late deliveries (`22.83%` vs. `26.97%`) and lower returns (`11.75%` vs. `13.13%`) than `Seller` fulfillment.

Read all 12 detailed insights with actionable recommendations in [reports/business_insights.md](reports/business_insights.md).

---

## 7. Exploratory Visualizations (`reports/figures/`)

### Monthly Revenue & Order Volume Trend
![Monthly Revenue and Orders Trend](reports/figures/01_monthly_revenue_orders_trend.png)

### Category Revenue vs. Return Rate
![Category Revenue and Return Rate](reports/figures/02_category_revenue_and_return_rate.png)

### Top 10 States & Regional Order Distribution
![Top States and Region Performance](reports/figures/03_top_states_and_region_performance.png)

### Order Status Mix & Payment Method RTO Risk
![Order Status and Payment Method](reports/figures/04_order_status_and_payment_method.png)

### Customer Return Reasons & Discount Band Impact
![Return Reasons and Discount Impact](reports/figures/05_return_reasons_and_discount_impact.png)

### Delivery SLA by Courier Partner & Fulfillment Channel
![Delivery SLA and Fulfillment](reports/figures/06_delivery_sla_and_fulfillment.png)

---

## 8. Tableau Dashboard Blueprints & Exports

> **Deliverable Disclosure:** These four dashboards are **detailed implementation blueprints** (layout specs, calculated fields, chart encodings, and filter logic), **not completed interactive `.twb`/`.twbx` Tableau workbooks**. All 5 clean, grain-safe CSV datasets needed to build them immediately in Tableau Desktop or Tableau Public are included in `data/tableau_exports/`.

| Dashboard | Blueprint Link | Primary Data Source (`data/tableau_exports/`) | Focus |
|---|---|---|---|
| **1. Executive Overview** | [dashboards/dashboard_1_executive_overview.md](dashboards/dashboard_1_executive_overview.md) | `tableau_orders_summary.csv` + `tableau_monthly_kpis.csv` | Headline KPIs, monthly dual-axis trends, order status, regional & payment mix |
| **2. Product Intelligence** | [dashboards/dashboard_2_product_intelligence.md](dashboards/dashboard_2_product_intelligence.md) | `tableau_order_items_detail.csv` | Category/sub-category revenue vs. net realization, top 15 products, price vs. volume |
| **3. Returns Intelligence** | [dashboards/dashboard_3_returns_intelligence.md](dashboards/dashboard_3_returns_intelligence.md) | `tableau_order_items_detail.csv` + `tableau_returns_intelligence.csv` | Category return rates, return reasons, discount-band curve, refund outflow & turnaround |
| **4. Regional Operations** | [dashboards/dashboard_4_regional_operations.md](dashboards/dashboard_4_regional_operations.md) | `tableau_orders_summary.csv` + `tableau_geography_summary.csv` | India state SLA map, top 15 cities, Tier 1–3 delivery days, courier & fulfillment scorecards |

See [dashboards/README.md](dashboards/README.md) for the design system, color palette, and grain-safety rules.

---

## 9. Setup & Execution Instructions

### A. Python Environment Setup
```bash
git clone https://github.com/mdshadik1/India-Commerce-Intelligence.git
cd India-Commerce-Intelligence
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### B. Download Raw Dataset & Run Pipeline
> Note: Raw CSV files in `data/raw/` are excluded from Git. Download the raw Kaggle dataset first before running `run_pipeline.py` (`kagglehub` downloads public datasets directly; if Kaggle authentication is needed, configure `KAGGLE_USERNAME`/`KAGGLE_KEY` in `.env` or `~/.kaggle/kaggle.json`).

```bash
python -m src.data_loading.download_dataset
python -m src.data_loading.inspect_raw
python run_pipeline.py
pytest -v
```

You can also explore the analysis interactively in [notebooks/01_india_commerce_eda_and_pipeline.ipynb](notebooks/01_india_commerce_eda_and_pipeline.ipynb).

### C. MySQL Setup & Status
> **MySQL Status:** The 7-table 3NF schema ([sql/01_schema.sql](sql/01_schema.sql)), 4 analytical views ([sql/02_views.sql](sql/02_views.sql)), 27 business analysis queries ([sql/03_business_queries.sql](sql/03_business_queries.sql)), CSV load scripts ([sql/00_load_data_infile.sql](sql/00_load_data_infile.sql) & [src/load_to_mysql.py](src/load_to_mysql.py)), and 7 normalized CSVs (`data/processed/mysql_tables/*.csv`) are created and PK/FK-validated in Python/SQLite tests; **live MySQL server data loading and analytical views have not yet been executed or verified against a running MySQL instance**.

To load into your local MySQL 8+ server:
```bash
# 1. Start MySQL locally (e.g., on macOS: brew services start mysql)
# 2. Configure local credentials (never commit .env)
cp .env.example .env
# Edit .env with your MYSQL_USER and MYSQL_PASSWORD

# 3. Create schema, load all 7 tables in FK order, and create views
python -m src.load_to_mysql
```
Then execute queries from [sql/03_business_queries.sql](sql/03_business_queries.sql) in MySQL Workbench or the `mysql` CLI.

---

## 10. Documentation & Learning Resources

- **Project Architecture:** [reports/project_architecture.md](reports/project_architecture.md)
- **Data Dictionary:** [reports/data_dictionary.md](reports/data_dictionary.md)
- **Data Quality Report:** [reports/data_quality_report.md](reports/data_quality_report.md)
- **Business Insights (12 Insights):** [reports/business_insights.md](reports/business_insights.md)
- **SQL Explanations (Schema, Views & 27 Queries):** [reports/sql_explanations.md](reports/sql_explanations.md)
- **50 Interview Questions & Answers:** [reports/interview_questions.md](reports/interview_questions.md)
- **Beginner Learning Notes (`learning_notes/`):**
  - [01 — Python, Pandas, NumPy & EDA](learning_notes/01_python_fundamentals_and_pandas.md)
  - [02 — SQL & MySQL Mastery](learning_notes/02_sql_and_mysql_mastery.md)
  - [03 — Tableau Visual Analytics](learning_notes/03_tableau_visual_analytics.md)
  - [04 — Project Walkthrough & Interview Pitch](learning_notes/04_project_walkthrough_and_interview_pitch.md)

---

## 11. Repository Folder Structure

```text
India-Commerce-Intelligence/
├── data/
│   ├── processed/mysql_tables/   # 7 normalized 3NF CSV tables for MySQL loading
│   └── tableau_exports/          # 5 grain-safe CSV exports for Tableau dashboards
├── dashboards/                   # 4 Tableau dashboard blueprints + design guide
├── learning_notes/               # Beginner-friendly Python, SQL, Tableau & interview guides
├── notebooks/                    # Executed EDA Jupyter notebook + builder script
├── reports/
│   ├── figures/                  # 6 PNG visualizations from Python EDA
│   └── *.md / *.json             # Quality report, data dictionary, insights, SQL guide, 50 Q&As
├── sql/                          # 3NF DDL schema, views, CSV loader, 27 SQL queries
├── src/                          # Modular Python ETL, cleaning, EDA, charting & MySQL loader
├── tests/                        # Automated pytest suite validating integrity & outputs
├── .env.example                  # Placeholder environment variable template (no secrets)
├── .gitignore
├── pytest.ini
├── requirements.txt
├── run_pipeline.py
└── README.md
```

---

## 12. Future Improvements

- Execute and verify `src/load_to_mysql.py` and `sql/02_views.sql` against a live MySQL 8+ instance.
- Build and publish the interactive `.twbx` workbook to Tableau Public using the 4 blueprints and `data/tableau_exports/`.
- Train an explainable return-prediction model (`is_returned`) using category, discount depth, payment mode, and city tier.
- Add GitHub Actions CI to run `pytest` on lightweight sample fixtures on every push.
