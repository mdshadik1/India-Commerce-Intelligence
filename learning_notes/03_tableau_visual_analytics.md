# Learning Notes 03: Tableau Visual Analytics (Beginner-Friendly Guide)

Every topic below follows our 6-step structure: Simple English → Real-Life Example → Project Example → Actual Tableau Formula/Setup → Why We Used It → Interview Q&A.

---

## 1. Dimensions vs Measures (Blue vs Green Pills)

### 1. Simple English
- **Dimensions** (usually Blue) are categories/labels you *slice by* (City, Category, Payment Method, Date).
- **Measures** (usually Green) are numbers you *do math on* (`SUM(Order Value)`, `AVG(Discount Pct)`).

### 2. Easy Real-Life Example
On a restaurant bill: "Pizza", "Pasta", "Dine-in" are **Dimensions** (what/where); "₹450", "2 items" are **Measures** (how much).

### 3. Project Example
In Dashboard 2 (`tableau_order_items_detail.csv`), `Category` and `Sub Category` are Dimensions on Rows, while `SUM(Item Total)` and `SUM(Quantity)` are Measures on Columns.

### 4. Actual Setup (`dashboards/dashboard_2_product_intelligence.md`)
- Rows: `Category` (Dimension)
- Columns: `SUM([Item Total])` (Measure)

### 5. Why We Used It
Knowing the difference stops beginners from accidentally averaging a `Postal Code` or grouping by `Price`.

### 6. Interview Q&A
- **Q1: What does Blue vs Green mean in Tableau?**  
  **A:** Blue = **Discrete** (individual distinct headers/buckets); Green = **Continuous** (unbroken numerical/time axis).
- **Q2: Can a numeric field like `Order Year` be a Dimension?**  
  **A:** Yes! You slice by `2024`, `2025`, `2026`—you never want Tableau to calculate `SUM(2024 + 2025)`.

---

## 2. Data Connections & Grain Safety

### 1. Simple English
A **Data Connection** links Tableau to your CSV or MySQL database. **Grain** means "what does one row represent?"

### 2. Easy Real-Life Example
If one receipt has 3 items, an item-level spreadsheet has 3 rows for that receipt. Summing the receipt's grand total across 3 rows triples the answer!

### 3. Project Example
We exported two primary Tableau CSVs: `tableau_orders_summary.csv` (1 row = 1 order, for Dashboard 1 & 4) and `tableau_order_items_detail.csv` (1 row = 1 item, for Dashboard 2 & 3).

### 4. Actual Setup (`dashboards/README.md`)
- Connect Dashboard 1 & 4 → `tableau_orders_summary.csv`
- Connect Dashboard 2 & 3 → `tableau_order_items_detail.csv`

### 5. Why We Used It
Separating order-grain and item-grain CSVs guarantees accurate `Total Orders` (`54,519`), `Gross Order Value` (`₹33.95 Cr`), and `AOV` (`₹6,228`) with zero double-counting.

### 6. Interview Q&A
- **Q1: Extract vs Live connection in Tableau—when do you use each?**  
  **A:** **Live** queries the database directly for up-to-the-second data; **Extract (`.hyper`)** takes a fast compressed snapshot in memory for speed and offline portability.
- **Q2: Why use `COUNTD([Order Id])` instead of `COUNT([Order Id])` in an item-level sheet?**  
  **A:** `COUNTD` counts distinct orders, preventing a 3-item order from counting as 3 separate orders.

---

## 3. Worksheets, KPI Cards & Chart Selection

### 1. Simple English
A **Worksheet** builds one individual chart or KPI card. A **Dashboard** combines multiple worksheets onto one interactive screen.

### 2. Easy Real-Life Example
Worksheets are individual car gauges (speedometer, fuel gauge, map). The Dashboard is the car's front console putting them together cleanly.

### 3. Project Example
- **KPI Cards:** Big single-number callouts at the top (`54,519 Orders`, `₹33.95 Cr Gross Value`, `12.54% Return Rate`).
- **Dual-Axis Combo Chart:** Monthly revenue line + monthly order volume bars.
- **Horizontal Bars:** Category revenue, Return Reasons, Top States.
- **Filled India Map:** Late delivery % by State (highlighting Uttarakhand `35.49%` & Jharkhand `35.44%`).

### 4. Actual Setup (`dashboards/dashboard_1_executive_overview.md`)
- Columns: `DATETRUNC('month', [Order Date])`
- Rows: `SUM([Order Value])` + `COUNTD([Order Id])` (Synchronized or Dual Axis)

### 5. Why We Used It
Each visual matches its analytical job: lines for time trends, horizontal bars for long category/state labels, and maps for geographic hotspots—with zero unnecessary pie charts!

### 6. Interview Q&A
- **Q1: Why avoid pie charts with 13 categories?**  
  **A:** Human eyes struggle to compare 13 slice angles; sorted horizontal bar charts communicate exact rankings immediately.
- **Q2: What makes a good KPI card?**  
  **A:** Clear title, large bold primary metric, readable unit (`Cr` or `%`), and minimal visual clutter.

---

## 4. Calculated Fields, Filters & Parameters

### 1. Simple English
- **Calculated Field:** A custom formula you write inside Tableau to create a new metric.
- **Filter:** Lets users narrow the dashboard (e.g., show only `2025` or only `Tier 3` cities).
- **Parameter:** A user-controlled slider/dropdown (e.g., "Highlight categories with Return Rate above X%") that feeds into calculated fields.

### 2. Easy Real-Life Example
A **Filter** is picking "Vegetarian only" on a food app. A **Parameter** is sliding a "Max Budget: ₹500" knob that dynamically re-colors restaurants green or red!

### 3. Project Example
In Dashboard 3, we create calculated fields for `Item Return Flag` and `Item Return Rate %`, plus global filters for `Order Year`, `Region`, `City Tier`, and `Category`.

### 4. Actual Formula Used (`dashboards/dashboard_3_returns_intelligence.md`)
```tableau
// Item Return Rate %
SUM(IIF([Is Returned], 1, 0)) / COUNT([Order Item Id])

// Sizing Return Flag
IIF([Return Reason] IN ("Size too small", "Size too large"), 1, 0)
```

### 5. Why We Used It
Dynamic aggregated ratios (`SUM(...) / COUNT(...)`) recalculate accurately whenever the user filters by year, state, or category—whereas pre-computed percentages averaged across rows would be mathematically wrong!

### 6. Interview Q&A
- **Q1: Why is `SUM([Returned]) / COUNT([Items])` correct in Tableau, while `AVG([Precomputed Return Rate])` is wrong?**  
  **A:** Averaging percentages ignores group sizes (Simpson's paradox). Always aggregate numerator and denominator separately!
- **Q2: What is Tableau's Order of Operations for Filters?**  
  **A:** Extract Filters → Data Source Filters → **Context Filters** → Dimension Filters → Measure Filters → Table Calc Filters. Add heavy top-N filters to **Context** so Top-N runs *after* your Year/Region filter!

---

## 5. Designing Executive Dashboards

### 1. Simple English
Dashboard design is about visual hierarchy: put the big headline KPIs at the **top**, major trends in the **middle**, and detailed breakdowns at the **bottom**, using consistent colors.

### 2. Easy Real-Life Example
A newspaper front page puts the big headline first, the main photo next, and detailed columns below—never all jammed into random corners.

### 3. Project Example
All 4 of our dashboards follow a consistent `1440 x 900` grid, Navy (`#1B365D`) for core metrics, Teal (`#008080`) for positive metrics, and Coral (`#D9534F`) exclusively for alerts (high return rates, late deliveries, RTOs).

### 4. Actual Setup (`dashboards/README.md`)
- Top Header: Title + Global Filters
- Row 1: 4–5 KPI Cards
- Row 2–3: 2×2 grid of core charts with action filters enabled

### 5. Why We Used It
Coloring *only* problems in Coral/Red trains an executive's eye to spot risks (`Fashion 25.26% return`, `Tier 3 35.56% late`) in under 5 seconds.

### 6. Interview Q&A
- **Q1: How many charts should sit on one dashboard?**  
  **A:** Typically 3–4 focused charts plus 3–5 KPI cards. Too many visuals slow rendering and overwhelm stakeholders.
- **Q2: How do Dashboard Actions improve UX?**  
  **A:** Clicking a bar (e.g., `Fashion - Women`) can filter all sibling charts on the page to show return reasons and discount tiers specifically for Women's Fashion.
