# Tableau Dashboards Guide — India Commerce Intelligence 360

> **Status Note:** Tableau Desktop is not accessible in this automated environment, so no `.twb` / `.twbx` workbook binary was fabricated. Instead, **5 clean, grain-safe Tableau-ready CSV files** have been exported to `data/tableau_exports/`, and complete step-by-step build blueprints for all 4 dashboards are documented here.

---

## 1. Exported Tableau Data Sources (`data/tableau_exports/`)

| File | Rows | Grain | Use For |
|---|---:|---|---|
| `tableau_orders_summary.csv` | 54,519 | 1 row per `order_id` | Dashboard 1 (Executive Overview) & Dashboard 4 (Regional & Operations) |
| `tableau_order_items_detail.csv` | 100,000 | 1 row per `(order_id, order_item_id)` | Dashboard 2 (Product Intelligence) & Dashboard 3 (Returns Intelligence) |
| `tableau_returns_intelligence.csv` | 12,536 | 1 row per `return_id` | Dashboard 3 (Deep-dive Return Reasons & Refund Processing) |
| `tableau_monthly_kpis.csv` | 33 | 1 row per `order_year_month` | Quick KPI validation & executive trend checks |
| `tableau_geography_summary.csv` | 32 | 1 row per `city` | Map validation & city/state scorecard checks |

### Critical Grain Rule (Interview-Ready Concept!)
- **Never** sum `order_value` or `amount_paid` inside an item-level table (`tableau_order_items_detail.csv`), because an order with 3 items would have its `order_value` summed 3 times!
- Use `tableau_orders_summary.csv` for **Total Orders**, **Gross Order Value**, **AOV**, **Order Status**, and **Delivery SLA**.
- Use `tableau_order_items_detail.csv` for **Product/Category Revenue (`item_total`)**, **Units Sold (`quantity`)**, and **Return Rate**.

---

## 2. Design Standards Across All 4 Dashboards

- **Canvas Size:** Fixed Size — Desktop Browser (`1440 x 900 px`)
- **Typography:** Tableau Regular / Bold (Titles: 16pt Bold, Sheet Titles: 11pt SemiBold, KPI Numbers: 24pt Bold, Labels: 9pt)
- **Color Palette (Colorblind-Safe Executive Theme):**
  - Primary Navy: `#1B365D` (Revenue, Delivered, Orders)
  - Accent Teal: `#008080` (Positive performance, Secondary metric)
  - Alert Coral: `#D9534F` (Returns, Late Deliveries, Cancellations, RTO)
  - Warm Amber: `#E69F00` (Warnings / Medium Risk)
  - Neutral Slate: `#5C6B73` (Supporting context)
- **Global Filters (Apply to Selected/All Related Worksheets):**
  - `Order Year` (`2024`, `2025`, `2026`)
  - `Region` (`South`, `West`, `North`, `East`, `Central`, `North-East`)
  - `Sale Event Clean` (`Regular / Non-Sale Day` vs Sale Events)
  - `City Tier` (`Tier 1`, `Tier 2`, `Tier 3`)

---

## 3. Dashboard Blueprints

1. [Dashboard 1: Executive Overview](dashboard_1_executive_overview.md)
2. [Dashboard 2: Product Intelligence](dashboard_2_product_intelligence.md)
3. [Dashboard 3: Returns Intelligence](dashboard_3_returns_intelligence.md)
4. [Dashboard 4: Regional and Operations Intelligence](dashboard_4_regional_operations.md)
