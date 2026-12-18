# Dashboard 2: Product Intelligence

**Primary Data Source:** `data/tableau_exports/tableau_order_items_detail.csv`

## Layout Structure (1440 x 900)
- **Top Header Banner:** Title `Product & Category Intelligence` + Global Filters (`Category`, `Fulfilled By`, `Order Year`, `Discount Band`).
- **Row 1 — 4 KPI Cards:**
  1. **Total Item Lines:** `COUNT([Order Item Id])` → `100,000`
  2. **Total Units Sold:** `SUM([Quantity])` → `130,761`
  3. **Gross Item Revenue:** `SUM([Item Total])` → `₹33.95 Cr`
  4. **Average Discount %:** `AVG([Discount Pct])` → `~30.5%`
- **Row 2 — Left (55% width): Category Revenue vs Net Realized Revenue (Side-by-Side / Bullet Bar Chart)**
  - **Rows:** `Category` sorted descending by `SUM([Item Total])`
  - **Columns:** `SUM([Item Total])` vs `SUM([Net Realized Item Value])`
  - **Insight Callout:** `Mobiles` (44.99%) and `Electronics` (31.01%) generate **76.00%** of gross revenue.
- **Row 2 — Right (45% width): Sub-Category Treemap / Packed Bubble or Horizontal Bar (Top 15 Sub-Categories)**
  - **Rows:** `Sub Category` (Top 15 by `SUM([Item Total])`)
  - **Columns:** `SUM([Item Total])`, Color: `[Return Rate %]` (Teal to Coral diverging)
- **Row 3 — Left (50% width): Top 15 Products Performance Table / Bar Chart**
  - **Rows:** `Product Id`, `Brand`, `Sub Category` (Filter Top 15 by `SUM([Item Total])`)
  - **Columns:** `SUM([Item Total])` + Text Labels for `Units Sold`, `Avg Rating`, and `Return Rate %`
- **Row 3 — Right (50% width): Category Price vs Volume Quadrant (Scatter Plot)**
  - **Columns:** `SUM([Quantity])` (Units Sold)
  - **Rows:** `AVG([Selling Price])` (Avg Selling Price)
  - **Detail/Label:** `Category`
  - **Size:** `SUM([Item Total])`

## Calculated Fields to Create in Tableau
- `Item Return Rate %`: `SUM(IIF([Is Returned], 1, 0)) / COUNT([Order Item Id])`
- `Revenue Leakage (Refunds)`: `SUM([Approved Refund Amount])`
- `Net Realization %`: `SUM([Net Realized Item Value]) / SUM([Gross Delivered Value])`
