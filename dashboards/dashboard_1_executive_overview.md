# Dashboard 1: Executive Overview

**Primary Data Source:** `data/tableau_exports/tableau_orders_summary.csv`  
**Secondary Data Source (for Net Revenue & Item Return Rate KPI card):** `data/tableau_exports/tableau_monthly_kpis.csv`

## Layout Structure (1440 x 900)
- **Top Header Banner:** Title `India Commerce Intelligence 360 — Executive Overview` + Subtitle `Synthetic Marketplace Performance (Jan 2024 – Sep 2026 | 54,519 Orders)` + Global Filters (`Order Year`, `Region`, `City Tier`, `Payment Method`).
- **Row 1 — 5 KPI Cards:**
  1. **Total Orders:** `COUNTD([Order Id])` → Expected full-sample value: `54,519`
  2. **Gross Order Value:** `SUM([Order Value])` (Format: `₹#,##0,," Cr"` or `₹#,##0`) → Expected: `₹33,95,23,989` (₹33.95 Cr)
  3. **Average Order Value (AOV):** `AVG([Order Value])` → Expected: `₹6,228`
  4. **Net Realized Revenue** *(from `tableau_monthly_kpis.csv`)*: `SUM([Net Realized Revenue])` → Expected: `₹29,46,64,848` (₹29.47 Cr)
  5. **Item Return Rate %** *(from `tableau_monthly_kpis.csv`)*: `SUM([Returned Items]) / SUM([Total Items])` → Expected: `12.54%`
- **Row 2 — Left (65% width): Monthly Gross Order Value & Order Volume (Dual-Axis Chart)**
  - **Columns:** `DATETRUNC('month', [Order Date])` (Continuous)
  - **Rows:** `SUM([Order Value])` (Line, Navy `#1B365D`) + `COUNTD([Order Id])` (Bar, Teal `#008080` at 30% opacity)
  - **Annotations:** Highlight October 2024 (`₹1.81 Cr`) and October 2025 (`₹1.77 Cr`) festive peaks.
- **Row 2 — Right (35% width): Order Status Breakdown (Horizontal Bar Chart)**
  - **Rows:** `Order Status` sorted descending by `COUNTD([Order Id])`
  - **Columns:** `COUNTD([Order Id])` with `% of Total` quick table calculation label (`Delivered 74.36%`, `Partially Returned 13.33%`, `Returned 6.99%`, `Cancelled 4.24%`, `RTO 1.09%`).
- **Row 3 — Left (50% width): Regional Revenue & Orders (Horizontal Bar Chart)**
  - **Rows:** `Region` (`South`, `West`, `North`, `East`, `Central`, `North-East`)
  - **Columns:** `SUM([Order Value])`, Color: `AVG([Order Value])`
- **Row 3 — Right (50% width): Payment Method Mix & RTO Risk (Bar Chart)**
  - **Rows:** `Payment Method` (`UPI`, `Cash on Delivery`, `Credit Card`, etc.)
  - **Columns:** `COUNTD([Order Id])`
  - **Tooltip:** Show `AOV` and `RTO Orders` (`SUM(IIF([Order Status]='RTO (Returned to Origin)', 1, 0))`).

## Calculated Fields to Create in Tableau
- `RTO Flag`: `IIF([Order Status] = "RTO (Returned to Origin)", 1, 0)`
- `RTO Rate %`: `SUM([RTO Flag]) / COUNTD([Order Id])`
- `Plus Member Label`: `IIF([Is Plus Member], "Plus Member", "Standard Customer")`
