# Learning Notes 02: SQL & MySQL Mastery (Beginner-Friendly Guide)

Every topic below follows our 6-step structure: Simple English → Real-Life Example → Project Example → Actual SQL → Why We Used It → Interview Q&A.

---

## 1. Database Basics & Tables

### 1. Simple English
A **database** is an organized digital filing cabinet (`india_commerce_intelligence`). A **table** is one drawer inside that cabinet (`orders`, `customers`, `products`), where each row is one record and each column is one attribute.

### 2. Easy Real-Life Example
Think of a school database: one table holds Student Profiles, another holds Courses, and another holds Exam Marks—instead of writing a student's home address on every single exam paper!

### 3. Project Example
Instead of keeping one giant repeating 56-column table, we normalized our data into 7 clean tables: `geography`, `customers`, `sellers`, `products`, `orders`, `order_items`, and `returns`.

### 4. Actual SQL Used (`sql/01_schema.sql`)
```sql
CREATE DATABASE IF NOT EXISTS india_commerce_intelligence
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE india_commerce_intelligence;
```

### 5. Why We Used It
Normalizing into multiple tables eliminates repetition (3NF), enforces data rules automatically, and mirrors how real production e-commerce companies store data.

### 6. Interview Q&A
- **Q1: Why use `DECIMAL(14,2)` instead of `FLOAT` for currency in MySQL?**  
  **A:** `FLOAT` can introduce binary rounding errors (`19.999999`), whereas `DECIMAL(14,2)` stores exact rupee-and-paisa financial amounts.
- **Q2: Why `ENGINE=InnoDB`?**  
  **A:** InnoDB is MySQL's default transactional engine supporting ACID compliance and Foreign Key constraints.

---

## 2. Primary Keys & Foreign Keys

### 1. Simple English
- A **Primary Key (PK)** is a unique ID badge for every row in a table (cannot be `NULL` or duplicated).
- A **Foreign Key (FK)** is a link pointing from a child table to a parent table's Primary Key, ensuring no orphan records exist.

### 2. Easy Real-Life Example
Your Aadhaar/Passport number is your **Primary Key**. When your Passport number appears on a flight booking, that column on the booking is a **Foreign Key** pointing back to the citizen registry.

### 3. Project Example
`orders.order_id` is a single-column PK. `order_items` uses a **composite PK** `(order_id, order_item_id)` because `order_item_id` (`1..5`) repeats across orders. `orders.customer_id` is an FK pointing to `customers.customer_id`.

### 4. Actual SQL Used (`sql/01_schema.sql`)
```sql
PRIMARY KEY (order_id, order_item_id),
CONSTRAINT fk_items_order
    FOREIGN KEY (order_id) REFERENCES orders (order_id)
    ON UPDATE CASCADE ON DELETE CASCADE
```

### 5. Why We Used It
Foreign keys physically block bad data—MySQL will reject an order item referencing a non-existent `order_id` or `product_id`.

### 6. Interview Q&A
- **Q1: Can a Primary Key contain `NULL`?**  
  **A:** Never! Every row must have a non-null, unique Primary Key.
- **Q2: Why did we load `geography` and `customers` BEFORE `orders` and `order_items`?**  
  **A:** Because with Foreign Keys active, parent rows must exist before child rows can reference them.

---

## 3. SELECT, WHERE, GROUP BY & HAVING

### 1. Simple English
- **`SELECT`**: Pick which columns to display.
- **`WHERE`**: Filter individual rows *before* grouping.
- **`GROUP BY`**: Collapse rows into summary buckets (e.g., per category or state).
- **`HAVING`**: Filter summary buckets *after* `GROUP BY` has run.

### 2. Easy Real-Life Example
Imagine sorting receipts: `WHERE` throws out receipts from last year *before* you add anything up; `GROUP BY` sums spending per store; `HAVING` keeps only stores where you spent over ₹10,000.

### 3. Project Example
In Q4 (`sql/03_business_queries.sql`), we group items by `category` and use `HAVING` to find only categories with return rates above `15%`.

### 4. Actual SQL Used (Q4)
```sql
SELECT p.category,
       ROUND(100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
HAVING ROUND(100.0 * SUM(CASE WHEN oi.is_returned = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) > 15.0;
```

### 5. Why We Used It
You cannot put `SUM(...) / COUNT(*) > 15` inside `WHERE` because aggregates don't exist yet during row filtering—`HAVING` exists specifically for post-aggregation filtering.

### 6. Interview Q&A
- **Q1: What is SQL's logical execution order?**  
  **A:** `FROM / JOIN` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY` → `LIMIT`.
- **Q2: Why did Q5 use `HAVING COUNT(*) >= 500`?**  
  **A:** To exclude tiny-volume sub-categories where 1 or 2 orders could distort ranking percentages.

---

## 4. JOINs (`INNER JOIN` vs `LEFT JOIN`) & `CASE`

### 1. Simple English
- **`INNER JOIN`**: Keeps only rows that have a match in *both* tables.
- **`LEFT JOIN`**: Keeps *all* rows from the left table, even if there is no match in the right table (fills right columns with `NULL`).
- **`CASE WHEN`**: SQL's `if / else if / else` logic inside a query.

### 2. Easy Real-Life Example
If you list all students (`LEFT`) and `LEFT JOIN` library fines (`RIGHT`), students with zero fines still appear (with `NULL` fine). An `INNER JOIN` would hide all fine-free students!

### 3. Project Example
In Q9, we `LEFT JOIN returns` onto `order_items` so non-returned items stay in the denominator (`COUNT(*)`) when calculating category return rates (including `Grocery` at `0.00%`). In Q10, `CASE` groups 7 payment methods into `Cash on Delivery (COD)` vs `Prepaid / Digital`.

### 4. Actual SQL Used (Q9 & Q10)
```sql
LEFT JOIN returns r ON oi.order_id = r.order_id AND oi.order_item_id = r.order_item_id
```
```sql
CASE WHEN o.payment_method = 'Cash on Delivery' THEN 'Cash on Delivery (COD)' ELSE 'Prepaid / Digital' END AS payment_group
```

### 5. Why We Used It
Without `LEFT JOIN`, calculating return rate would return `100%` for every category! And `CASE` lets us roll up 7 payment methods into a crisp executive risk comparison.

### 6. Interview Q&A
- **Q1: Why `COUNT(r.return_id)` instead of `COUNT(*)` after a `LEFT JOIN`?**  
  **A:** `COUNT(*)` counts every row (including `NULL`s), whereas `COUNT(r.return_id)` ignores `NULL`s and counts only actual returns!
- **Q2: What happens if you put a filter on the right table (`WHERE r.return_status = 'Approved'`) after a `LEFT JOIN`?**  
  **A:** It silently turns the `LEFT JOIN` into an `INNER JOIN` by dropping all `NULL` rows! Put it inside `SUM(CASE WHEN r.return_status = 'Approved' ...)` or the `ON` clause instead.

---

## 5. Subqueries & Common Table Expressions (CTEs)

### 1. Simple English
- A **Subquery** is a query nested inside another query.
- A **CTE (`WITH name AS (...)`)** gives that inner query a clean name at the top of your SQL script so you can read it step-by-step from top to bottom.

### 2. Easy Real-Life Example
Instead of stuffing 5 math equations into one giant bracketed line, a CTE writes Step 1 on line 1 (`monthly_rev`), Step 2 on line 2, and prints the final table at the end.

### 3. Project Example
In Q18, we compute `order_kpis` in one CTE and `item_kpis` in a second CTE, then `CROSS JOIN` them so order totals and item totals never corrupt each other's grain!

### 4. Actual SQL Used (Q18)
```sql
WITH order_kpis AS (
    SELECT COUNT(*) AS total_orders, ROUND(SUM(order_value), 2) AS gross_order_value_inr FROM orders
),
item_kpis AS (
    SELECT COUNT(*) AS total_item_rows, ROUND(SUM(net_realized_item_value), 2) AS net_realized_revenue_inr FROM order_items
)
SELECT * FROM order_kpis CROSS JOIN item_kpis;
```

### 5. Why We Used It
CTEs make complex multi-grain analytics clean, readable, and easy to debug in interviews.

### 6. Interview Q&A
- **Q1: When would you prefer a CTE over a subquery?**  
  **A:** Whenever readability matters, when the same intermediate result is referenced multiple times, or when layering multi-step aggregations + window functions.
- **Q2: Explain the correlated subquery in Q14.**  
  **A:** For each product row in the outer query, the inner query computes `AVG(product_revenue_inr)` specifically for that product's `category` (`WHERE pr2.category = pr.category`).

---

## 6. Window Functions (`OVER`, `RANK`, `DENSE_RANK`, `ROW_NUMBER`, `LAG`, Running Totals)

### 1. Simple English
A **Window Function** performs calculations *across related rows* (like running totals, rankings, or comparing to last month) **without collapsing rows** like `GROUP BY` does!

### 2. Easy Real-Life Example
In a race scoreboard, `GROUP BY` only gives you "fastest time per country," losing the athletes' names. A **Window Function** keeps every athlete's row AND adds a column showing their rank (`1, 2, 3`) within their country!

### 3. Project Example
- **Q21:** Running total revenue (`SUM(...) OVER (ORDER BY order_month)`) and Month-over-Month growth % using `LAG(...)`.
- **Q23:** Top 3 products inside each category using `DENSE_RANK() OVER (PARTITION BY category ORDER BY gross_revenue_inr DESC)`.

### 4. Actual SQL Used (Q21 & Q23)
```sql
SUM(monthly_gross_revenue_inr) OVER (ORDER BY order_month) AS cumulative_revenue_inr,
LAG(monthly_gross_revenue_inr) OVER (ORDER BY order_month) AS prev_month_revenue_inr
```
```sql
DENSE_RANK() OVER (PARTITION BY category ORDER BY gross_revenue_inr DESC) AS category_rank
```

### 5. Why We Used It
Window functions answer core business questions—MoM growth, rolling 3-month averages, Pareto cumulative revenue share, and Top-N per group—in a single clean pass.

### 6. Interview Q&A
- **Q1: What is the difference between `RANK()`, `DENSE_RANK()`, and `ROW_NUMBER()`?**  
  **A:** For tied values `[100, 100, 90]`: `ROW_NUMBER` = `1, 2, 3`; `RANK` = `1, 1, 3` (skips 2); `DENSE_RANK` = `1, 1, 2` (no gap).
- **Q2: Why use `NULLIF(LAG(...), 0)` when computing MoM growth %?**  
  **A:** If the previous month had `0` revenue, dividing by `0` crashes the query; `NULLIF(..., 0)` turns `0` into `NULL` so SQL safely returns `NULL` instead of an error.
