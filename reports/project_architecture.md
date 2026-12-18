# Project Architecture — India Commerce Intelligence 360

## 1. End-to-End Architecture Diagram

```mermaid
flowchart LR
    A["KaggleHub API\n(abirambharathisa/india-e-commerce-orders-and-returns-2024-2026)"] --> B["data/raw/\n(165,157 rows preserved untouched)"]
    B --> C["Python ETL & Cleaning\n(src/data_loading & src/cleaning)"]
    C --> D["Reproducible Working Sample\n(54,519 complete orders / 100,000 items, seed=42)"]
    D --> E["EDA & Charts\n(src/analysis & src/visualization)"]
    D --> F["7 Normalized 3NF Tables\n(data/processed/mysql_tables/)"]
    D --> G["Grain-Safe Tableau CSVs\n(data/tableau_exports/)"]
    F --> H["MySQL Database\n(india_commerce_intelligence\n+ 4 Views + 27 Business Queries)"]
    G --> I["4 Tableau Dashboards\n(Executive, Product, Returns, Regional/Ops)"]
    E --> J["Reports & Learning Material\n(reports/ & learning_notes/)"]
```

---

## 2. Key Architectural Design Decisions

1. **Raw Data Immutability:**
   - `data/raw/india_ecommerce_orders_returns.csv` is downloaded once and never modified. All downstream scripts read from `data/raw/` and write outputs to `data/processed/`, `data/tableau_exports/`, and `reports/`.
2. **Order-Intact Sampling (`order_id` Grain):**
   - Selecting ~100,000 rows randomly at the *item* level would break multi-item orders (`order_value != SUM(item_total)`).
   - Instead, `select_reproducible_working_sample()` shuffles unique `order_id`s with `RANDOM_SEED = 42` and selects `54,519` complete orders totaling **exactly `100,000` item rows**.
3. **3NF Relational Normalization in MySQL:**
   - Verified functional dependencies programmatically (`max nunique == 1`) before splitting into `geography`, `customers`, `sellers`, `products`, `orders`, `order_items`, and `returns`.
   - Enforces referential integrity via `PRIMARY KEY`, composite keys `(order_id, order_item_id)`, `FOREIGN KEY`, and query-aligned `INDEX` definitions.
4. **Grain Separation for BI & SQL Accuracy:**
   - Order-level metrics (`Total Orders`, `Gross Order Value`, `AOV`, `Delivery SLA`) are computed at the `orders` grain.
   - Line-item metrics (`Product Revenue`, `Units Sold`, `Return Rate`) are computed at the `order_items` grain.
   - Dedicated Tableau exports (`tableau_orders_summary.csv` vs `tableau_order_items_detail.csv`) prevent accidental double-counting in self-service BI.
5. **Credential Safety:**
   - Zero hardcoded credentials. MySQL connection details are injected via `.env` (templated by `.env.example`) and `python-dotenv`.
