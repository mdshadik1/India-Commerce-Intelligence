# Dashboard 4: Regional and Operations Intelligence

**Primary Data Source:** `data/tableau_exports/tableau_orders_summary.csv`  
**Secondary Data Source (Fulfillment Channel SLA):** `data/tableau_exports/tableau_order_items_detail.csv`

## Layout Structure (1440 x 900)
- **Top Header Banner:** Title `Regional & Fulfillment Operations Intelligence` + Filters (`Region`, `State`, `City Tier`, `Courier Partner`, `Order Year`).
- **Row 1 — 4 KPI Cards:**
  1. **Active States / Cities:** `COUNTD([State])` (`18`) / `COUNTD([City])` (`32`)
  2. **Avg Actual Delivery Days:** `AVG([Actual Delivery Days])` → `2.78 days`
  3. **Late Delivery Rate %:** `AVG([Is Late Delivery])` → `24.44%`
  4. **Cancelled + RTO Order Share %:** `SUM(IIF([Order Status] IN ('Cancelled','RTO (Returned to Origin)'), 1, 0)) / COUNTD([Order Id])` → `5.32%`
- **Row 2 — Left (50% width): India State Map — Orders & Late Delivery Risk**
  - **Geographic Role:** Set `State` to *State/Province* (Country: India) and `City` to *City*.
  - **Marks:** Filled Map by `State`
  - **Color:** `AVG([Is Late Delivery])` (Teal = low late rate, Coral = high late rate — highlights `Uttarakhand 35.49%` and `Jharkhand 35.44%`)
  - **Tooltip:** `Orders`, `Gross Order Value`, `Avg Delivery Days`, `Late Delivery Rate %`.
- **Row 2 — Right (50% width): Top 15 Cities by Orders & AOV (Horizontal Bar)**
  - **Rows:** `City` (Top 15 by `COUNTD([Order Id])`)
  - **Columns:** `COUNTD([Order Id])`, Color by `City Tier`
- **Row 3 — Left (50% width): City Tier Delivery SLA Comparison (Combo Bar)**
  - **Rows:** `City Tier` (`Tier 1`, `Tier 2`, `Tier 3`)
  - **Columns:** `AVG([Actual Delivery Days])` (`1.99` vs `3.05` vs `5.29 days`) and `AVG([Is Late Delivery])` (`23.40%`, `20.91%`, `35.56%`)
- **Row 3 — Right (50% width): Courier Partner & Fulfillment Channel Scorecard**
  - **Rows:** `Courier Partner` (`Courier A`, `In-house Logistics`, `Courier B`, `Courier C`)
  - **Columns:** `COUNTD([Order Id])`, `AVG([Promised Delivery Days])`, `AVG([Actual Delivery Days])`, `AVG([Is Late Delivery])`
  - **Sub-panel / Tooltip:** Compare `Marketplace Warehouse` (`11.75%` return rate, `22.83%` late rate) vs `Seller` (`13.13%` return rate, `26.97%` late rate) from `tableau_order_items_detail.csv`.

## Calculated Fields to Create in Tableau
- `Late Delivery Rate %`: `AVG([Is Late Delivery])`
- `Delivery Variance Days`: `[Actual Delivery Days] - [Promised Delivery Days]`
- `Severe Delay Flag (2+ Days)`: `IIF([Delivery Delay Days] >= 2, 1, 0)`
