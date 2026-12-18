# Dashboard 3: Returns Intelligence

**Primary Data Source:** `data/tableau_exports/tableau_order_items_detail.csv` (for Return Rate denominators)  
**Secondary Data Source:** `data/tableau_exports/tableau_returns_intelligence.csv` (for Return Reasons & Refund Mode breakdown)

## Layout Structure (1440 x 900)
- **Top Header Banner:** Title `Returns, Refunds & Margin Leakage Intelligence` + Filters (`Category`, `Order Year`, `Return Reason`, `Payment Method`, `Discount Band`).
- **Row 1 — 5 KPI Cards:**
  1. **Returned Items:** `SUM(IIF([Is Returned], 1, 0))` → `12,536`
  2. **Overall Item Return Rate %:** `SUM(IIF([Is Returned], 1, 0)) / COUNT([Order Item Id])` → `12.54%`
  3. **Approved Refund Outflow:** `SUM([Approved Refund Amount])` → `₹2.58 Cr`
  4. **Return Approval Rate %** *(from `tableau_returns_intelligence.csv`)*: `COUNTD(IIF([Return Status]='Approved', [Return Id], NULL)) / COUNTD([Return Id])` → `94.81%` (11,886 / 12,536)
  5. **Avg Refund Processing Days:** `AVG([Refund Days])` → `5.00 days`
- **Row 2 — Left (50% width): Return Rate % by Category (Sorted Horizontal Bar with Reference Line)**
  - **Rows:** `Category` sorted descending by `[Item Return Rate %]`
  - **Columns:** `[Item Return Rate %]`
  - **Reference Line:** Overall average (`12.54%`)
  - **Color:** Red/Coral (`#D9534F`) for categories > 15% (`Fashion - Women 25.26%`, `Fashion - Men 22.53%`, `Footwear 21.70%`).
- **Row 2 — Right (50% width): Return Reasons Breakdown (Horizontal Bar)**
  - **Data Source:** `tableau_returns_intelligence.csv`
  - **Rows:** `Return Reason`
  - **Columns:** `COUNTD([Return Id])`, Label: `% of Returns` + `SUM([Refund Amount])`
- **Row 3 — Left (50% width): Monthly Return Rate % & Return Volume Trend**
  - **Columns:** `DATETRUNC('month', [Order Date])`
  - **Rows:** `[Item Return Rate %]` (Line) + `SUM(IIF([Is Returned], 1, 0))` (Bars)
- **Row 3 — Right (50% width): Return Rate by Discount Band (Bar Chart)**
  - **Columns:** `Discount Band` (`0% (No Discount)`, `1-20%`, `21-40%`, `41-60%`, `60%+`)
  - **Rows:** `[Item Return Rate %]` (Shows jump from `2.99%` at 0% discount to `41.27%` at 60%+ discount!)

## Calculated Fields to Create in Tableau
- `Item Return Flag`: `IIF([Is Returned], 1, 0)`
- `Item Return Rate %`: `SUM([Item Return Flag]) / COUNT([Order Item Id])`
- `Sizing Return Flag`: `IIF([Return Reason] IN ("Size too small", "Size too large"), 1, 0)`
