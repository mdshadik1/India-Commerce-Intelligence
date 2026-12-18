# 50 Project Interview Questions & Answers — India Commerce Intelligence 360

Use these 50 questions to practice explaining and defending every technical, analytical, and business aspect of **India Commerce Intelligence 360**.

---

## Part 1: Project Overview & Data Authenticity (Q1–Q10)

1. **Tell me about your India Commerce Intelligence 360 project.**  
   It is an end-to-end Indian e-commerce analytics project analyzing 100,000 order-item records (54,519 complete orders) across 2024–2026 using Python, MySQL, and Tableau. I built a modular ETL pipeline, normalized the data into 7 relational tables, wrote 27 business SQL queries, and designed 4 executive dashboards focused on sales, products, returns, and regional logistics.

2. **Is this real company data? How did you verify its authenticity?**  
   No—this is a **synthetic** dataset (`abirambharathisa/india-e-commerce-orders-and-returns-2024-2026`, CC0 license) created to simulate an Indian online marketplace. I checked its Kaggle documentation and provenance before starting and explicitly disclosed its synthetic nature in the README and reports.

3. **Why did you sample ~100,000 records instead of using all 165,157 rows, and how did you do it safely?**  
   The project scope targeted ~100,000 working records while preserving the raw dataset untouched. Crucially, I sampled **by complete `order_id`** (`54,519` orders using `RANDOM_SEED = 42`) rather than random individual rows, so multi-item orders were never split and `SUM(item_total) == order_value` stayed 100% intact.

4. **Why didn't you calculate profit or gross margin in this project?**  
   Because the dataset contains MRP, selling price, discounts, fees, and refunds—but **no product cost (COGS), commission, or shipping cost incurred by the marketplace**. Calculating profit without cost data would require fabricating numbers, which violates data integrity. Instead, I engineered `net_realized_item_value` (`gross_delivered_value - approved_refund_amount`).

5. **Can you do Customer Lifetime Value (CLV) or RFM segmentation on this dataset?**  
   Only on a descriptive/educational basis, with a clear caveat: although there are `16,861` consistent `customer_id`s in the sample, the data is synthetic and lacks cost/margin data, so any RFM/CLV analysis reflects simulated marketplace patterns rather than verified real-world customer behavior.

6. **What is the difference between gross order value, amount paid, and net realized item revenue in your project?**  
   - `gross_order_value` (`₹33.95 Cr`): Sum of `order_value` across all `54,519` orders placed.  
   - `total_amount_paid` (`₹33.78 Cr`): `order_value - coupon_discount + shipping_fee + cod_fee`.  
   - `net_realized_item_revenue` (`₹29.47 Cr`): Value of delivered/returned items (`₹32.05 Cr`, excluding cancelled and RTO items) minus approved refunds (`₹2.58 Cr`).

7. **What are the biggest data quality findings from your inspection?**  
   Zero exact duplicates, zero composite-key `(order_id, order_item_id)` duplicates, and zero mathematical mismatches. All missing values were structurally meaningful—e.g., `4,312` missing `shipped_datetime` values matched the exact `4,312` cancelled items, and `87,464` missing `return_id` values matched non-returned items.

8. **Why did `refund_days` have more missing values (`88,114`) than `return_id` (`87,464`)?**  
   The difference (`88,114 - 87,464 = 650`) corresponds exactly to the **`650` Rejected return requests**, where no refund was issued (`refund_amount = 0.0`, `refund_days = NULL`).

9. **What is the overall return rate, and why are there two ways to report it?**  
   Across all `100,000` ordered items, the return rate is **`12.54%`** (`12,536 / 100,000`). Excluding `4,312` cancelled and `1,082` RTO items that never reached customers, the return rate among delivered items is **`13.25%`** (`12,536 / 94,606`). Stating the denominator clearly prevents confusion.

10. **What are the main limitations of this project?**  
    (1) Synthetic dataset covering Jan 2024–Sep 2026; (2) No COGS/marketing spend data (so no profit/ROI); (3) MySQL import scripts were prepared and schema-checked, while live MySQL loading requires a local MySQL daemon and `.env` credentials; (4) Tableau Desktop GUI wasn't used to save `.twb` files—clean CSVs and full build guides were delivered instead.

---

## Part 2: Python, Pandas & ETL (Q11–Q22)

11. **How did you read large CSV files memory-efficiently in Python?**  
    I used `pd.read_csv(..., chunksize=50000, low_memory=False)` in `load_raw_dataset()`, processing chunks before concatenation, and avoided loading unnecessary intermediate copies.

12. **Why did you use pandas nullable `Int64` instead of standard `int64` or `float64` for `review_rating` and `actual_delivery_days`?**  
    Standard NumPy `int64` cannot hold `NaN`, so pandas forces columns with missing values into `float64` (showing `4.0` instead of `4`). Pandas nullable `Int64` keeps exact integers while cleanly supporting `pd.NA` for missing values.

13. **How did you verify that normalizing customers and products wouldn't cause conflicts?**  
    Before splitting tables, I checked `df.groupby('customer_id')[col].nunique().max()` and `df.groupby('product_id')[col].nunique().max()`. Every customer, product, seller, and city attribute returned `1`, proving 100% functional dependency!

14. **Why did you create `sale_event_clean` instead of overwriting `sale_event`?**  
    In the raw schema and MySQL `orders` table, preserving `NULL` in `sale_event` accurately represents "no sale event." Adding `sale_event_clean = 'Regular / Non-Sale Day'` makes `GROUP BY` and Tableau filters beginner-friendly without destroying raw fidelity.

15. **How did you avoid double-counting `order_value` during Python EDA?**  
    I created `orders_df = df.drop_duplicates(subset=['order_id'])` before computing order-level KPIs (`Total Orders`, `Gross Order Value`, `AOV`, `Late Delivery Rate`), while using the full `df` for item-level metrics (`item_total`, `quantity`, `return_rate`).

16. **How did you engineer `discount_band` and `age_group`?**  
    Using `pd.cut()` with explicit bin boundaries (e.g., `[-0.01, 0, 20, 40, 60, 100]` for discounts) so items with `0%` discount sit in their own bucket (`0% (No Discount)`) rather than mixing with `1-20%`.

17. **What consistency checks did your cleaning script run?**  
    It checked: `selling_price * quantity == item_total`, `SUM(item_total) == order_value` per order, `COUNT(*) == items_count` per order, `is_returned == return_id.notna()`, `age` bounds (`18-70`), non-positive prices/quantities, and whether cancelled items had shipping dates (`0` violations across all 10 checks).

18. **How did you handle logging and error handling in your Python pipeline?**  
    I built `src/logger.py` to stream logs simultaneously to `stdout` and `logs/pipeline.log` with timestamps, and wrapped KaggleHub downloads, file lookups, and MySQL connections with explicit `FileNotFoundError` / `EnvironmentError` messages.

19. **Why did you avoid hardcoding credentials in `src/load_to_mysql.py`?**  
    Passwords and usernames are read from environment variables via `python-dotenv` (`.env` is gitignored; `.env.example` provides the template). That prevents credential leaks on GitHub.

20. **What Matplotlib/Seaborn fix did you catch during execution?**  
    The initial chart run flagged a font glyph warning for `₹` (`U+20B9`) in Arial on macOS, which would render as a blank box. I caught it in the logs, switched chart labels to `INR`, added x-axis padding so labels don't clip, and re-verified zero warnings.

21. **How did you test your Python code?**  
    I wrote automated `pytest` unit tests in `tests/` verifying working sample completeness (no split orders, exact 100,000 rows), data-cleaning consistency checks, and primary/foreign key integrity across all 7 normalized MySQL export tables.

22. **If a colleague reruns `run_pipeline.py` on another machine, will they get the exact same 100,000 rows?**  
    Yes! `select_reproducible_working_sample()` sorts `order_id`s before permuting with `np.random.default_rng(42)`, making the 54,519-order / 100,000-row sample 100% deterministic.

---

## Part 3: MySQL & Advanced SQL (Q23–Q35)

23. **Walk me through your MySQL schema (`india_commerce_intelligence`).**  
    It has 7 InnoDB tables in 3NF: `geography`, `customers`, `sellers`, `products`, `orders`, `order_items`, and `returns`, linked by Primary Keys and Foreign Keys (`ON UPDATE CASCADE`), plus indexes on high-filter columns (`order_datetime`, `order_status`, `category`, `is_returned`, etc.).

24. **Why does `order_items` have a composite primary key `(order_id, order_item_id)` instead of a single `order_item_id`?**  
    Because `order_item_id` only takes values `1` to `5` within each order—it is NOT globally unique! Only the pair `(order_id, order_item_id)` uniquely identifies each line item.

25. **Why is `returns` linked to `order_items` via a composite foreign key `(order_id, order_item_id)`?**  
    Because returns happen at the *item* level (an order can be `Partially Returned` where 1 of 3 items is returned), and `returns` has a `UNIQUE KEY` on `(order_id, order_item_id)` enforcing at most one return record per item.

26. **What is the difference between `WHERE` and `HAVING` in your SQL queries?**  
    `WHERE` filters individual rows *before* grouping (e.g., `WHERE order_value > 50000` in Q3), whereas `HAVING` filters aggregated groups *after* `GROUP BY` (e.g., `HAVING return_rate_pct > 15.0` in Q4 or `HAVING COUNT(*) >= 500` in Q5).

27. **Why did you use `LEFT JOIN returns` instead of `INNER JOIN returns` in Q9?**  
    An `INNER JOIN` would drop all non-returned items, making every category's return rate appear as `100%`! A `LEFT JOIN` keeps all `100,000` ordered items in the denominator while counting `COUNT(r.return_id)` in the numerator.

28. **How did you prevent double-counting `order_value` in SQL when joining `orders` and `order_items`?**  
    In Q1, I used `SUM(CASE WHEN oi.order_item_id = 1 THEN o.order_value ELSE 0 END)`. In Q18, I computed order KPIs and item KPIs in two separate CTEs and combined them cleanly.

29. **Explain how you calculated Month-over-Month (MoM) revenue growth % in SQL (Q21).**  
    First, a CTE aggregates monthly `order_value`. Then `LAG(monthly_gross_revenue_inr) OVER (ORDER BY order_month)` fetches the previous month's revenue, and `NULLIF(..., 0)` prevents division-by-zero errors.

30. **What is the difference between `ROW_NUMBER()`, `RANK()`, and `DENSE_RANK()` in your queries?**  
    - `ROW_NUMBER()` gives unique sequential numbers (`1, 2, 3, ...`), used in Q24 for top 2 cities per region.  
    - `RANK()` leaves gaps after ties (`1, 2, 2, 4`), used in Q27.  
    - `DENSE_RANK()` leaves no gaps after ties (`1, 2, 2, 3`), used in Q23 for top 3 products per category.

31. **How did you compute the 3-month moving average in Q22?**  
    Using `AVG(monthly_revenue_inr) OVER (ORDER BY order_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)`, averaging the current month and the two preceding months.

32. **Why did you create SQL Views (`02_views.sql`)?**  
    Views like `vw_orders_enriched` and `vw_order_items_enriched` encapsulate multi-table joins once so analysts and BI tools don't have to rewrite 5-table joins repeatedly—and keep order vs item grain separated.

33. **How did you load data safely into MySQL in `src/load_to_mysql.py`?**  
    I loaded parent tables before child tables (`geography -> customers -> sellers -> products -> orders -> order_items -> returns`) with `FOREIGN_KEY_CHECKS = 1`, converted empty CSV strings to SQL `NULL`, and inserted in batches of 2,000 rows using parameterized `%s` placeholders.

34. **What does `COALESCE` do in Q9?**  
    `COALESCE(SUM(...), 0)` replaces `NULL` with `0` for categories like `Grocery` that have zero returns, ensuring clean numeric reporting.

35. **How does Pareto analysis work in Q25?**  
    A window sum ordered by descending category revenue (`SUM(...) OVER (ORDER BY gross_item_revenue_inr DESC) / SUM(...) OVER ()`) calculates cumulative revenue share, proving `Mobiles + Electronics = 76.00%` of revenue.

---

## Part 4: Tableau & Business Insights (Q36–Q50)

36. **Why did you export separate `tableau_orders_summary.csv` and `tableau_order_items_detail.csv` files?**  
    To eliminate grain traps! Order-level KPIs (`Total Orders`, `Gross Order Value`, `AOV`) live safely in `tableau_orders_summary.csv`, while product and return KPIs live in `tableau_order_items_detail.csv`.

37. **What are your 4 Tableau dashboards and who is the audience for each?**  
    (1) Executive Overview (leadership KPIs & trends); (2) Product Intelligence (merchandising/category managers); (3) Returns Intelligence (reverse-logistics & catalog quality teams); (4) Regional & Operations Intelligence (supply-chain & courier managers).

38. **What was the most surprising insight in this dataset?**  
    The sharp disconnect between revenue and returns: `Mobiles` + `Electronics` generate **76.00%** of gross revenue with only **6.3%–7.4%** return rates, whereas `Fashion - Women`, `Fashion - Men`, and `Footwear` generate **6.86%** of revenue yet cause **63.08%** of all returns!

39. **How do discounts affect product returns?**  
    Return rates rise steeply with discount depth: **2.99%** at `0%` discount, **5.88%** at `1–20%`, **10.73%** at `21–40%`, **19.91%** at `41–60%`, and **41.27%** at `60%+` off. Deep discounting attracts high-return impulse buying.

40. **What is the biggest operational risk with Cash on Delivery (COD)?**  
    COD (`24.01%` of orders) accounts for **100% (`593/593`) of all RTO (Returned to Origin) orders** (`4.53%` RTO rate vs `0.00%` for UPI/cards) and has a `15.05%` return rate vs `11.79%` for UPI.

41. **What are the top reasons customers return items, and what should the business do?**  
    `Quality not as expected` (`19.36%`) and sizing mismatches (`Size too small` `15.56%` + `Size too large` `10.62%` = `26.18%`). Recommended actions: standardized brand size guides, "runs small/large" fit badges, and better listing imagery.

42. **Which region and state generate the most sales?**  
    `South` leads regions (`18,769` orders, `₹12.01 Cr`, AOV `₹6,397`), followed by `West` (`₹8.47 Cr`). Top state is **Maharashtra** (`10,056` orders, `₹6.22 Cr`), followed by **Karnataka** (`₹3.96 Cr`).

43. **Where is delivery SLA failing the most?**  
    **Tier 3 cities** suffer a **`35.56%` late delivery rate** (`5.29` avg days vs `1.99` in Tier 1 and `3.05` in Tier 2). **Uttarakhand** (`35.49%` late) and **Jharkhand** (`35.44%` late) also show the highest state return rates (`16.08%` and `15.49%`).

44. **Does Marketplace Warehouse fulfillment beat Seller fulfillment?**  
    Yes: `Marketplace Warehouse` has a **`22.83%` late delivery rate** and **`11.75%` return rate**, outperforming `Seller` fulfillment (`26.97%` late, `13.13%` return rate).

45. **How do festive sale events impact performance?**  
    `Diwali Sale` achieves the highest AOV (`₹6,883`), and October peaks at `₹1.81 Cr` (2024) and `₹1.77 Cr` (2025). However, sale-event return rates run `15.7%–17.2%` vs `11.41%` on non-sale days.

46. **What causes pre-shipment cancellations (`₹1.48 Cr` lost order value)?**  
    `Changed my mind` (`593` orders) and `Found cheaper elsewhere` (`580`) make up `50.8%` of cancellations, while `Delivery time too long` drives `467` cancellations (`₹25.61 lakh`).

47. **What is the difference between a Dimension and a Measure in Tableau?**  
    Dimensions are qualitative attributes used to slice data (`Category`, `State`, `Payment Method`), while Measures are quantitative numbers aggregated (`SUM(Order Value)`, `AVG(Discount Pct)`).

48. **Why do you use `COUNTD([Order Id])` instead of `COUNT([Order Id])` in Tableau?**  
    `COUNTD` counts distinct orders, preventing multi-item rows from inflating order counts.

49. **Which chart type did you choose for monthly trends and why?**  
    A dual-axis combo chart (line for revenue + bars for order count) clearly reveals seasonal October peaks across both volume and value without clutter.

50. **If given 2 more weeks on this project, what would you add next?**  
    A logistic/gradient-boosted return-risk scorecard predicting `is_returned` at checkout, automated MySQL-to-Tableau live refresh documentation, and a Streamlit/Power BI companion app.
