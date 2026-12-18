# Learning Notes 01: Python, Pandas, NumPy & EDA (Beginner-Friendly Guide)

Every topic below follows the same 6-step learning method:
1. Simple English explanation
2. Easy real-life example
3. Example from our project (**India Commerce Intelligence 360**)
4. Actual code used in our project
5. Why we used it
6. 2–3 Interview Questions & Answers

---

## 1. Variables & Data Types

### 1. Simple English
A **variable** is a labeled box that stores a value in memory. A **data type** tells Python what kind of value is inside the box (whole numbers `int`, decimals `float`, text `str`, or `True`/`False` `bool`).

### 2. Easy Real-Life Example
Think of a shipping label: `weight_kg = 2.5` (decimal/`float`), `items = 3` (whole number/`int`), `city = "Pune"` (text/`str`), `is_delivered = True` (`bool`).

### 3. Project Example
In `src/config.py`, we store our target sample size (`100000`), random seed (`42`), and Kaggle dataset ID in named variables.

### 4. Actual Code Used (`src/config.py`)
```python
KAGGLE_DATASET_ID = "abirambharathisa/india-e-commerce-orders-and-returns-2024-2026"
TARGET_WORKING_ROWS = int(os.getenv("TARGET_WORKING_ROWS", "100000"))
RANDOM_SEED = int(os.getenv("RANDOM_SEED", "42"))
```

### 5. Why We Used It
Keeping settings in typed variables inside `src/config.py` means if we ever want to change `100000` to `150000`, we change it in **one place** instead of hunting through 10 files.

### 6. Interview Q&A
- **Q1: What happens if you divide two integers in Python (`10 / 4`)?**  
  **A:** Python returns a `float` (`2.5`). Use `//` (`10 // 4 = 2`) for integer floor division.
- **Q2: Why did we wrap `os.getenv(...)` with `int(...)`?**  
  **A:** Environment variables always come in as strings (`"100000"`). Wrapping with `int()` converts text into a number we can do math with.

---

## 2. Functions

### 1. Simple English
A **function** is a reusable mini-machine: you pass inputs (parameters), it performs a job, and it returns an output.

### 2. Easy Real-Life Example
A coffee machine: input = water + coffee beans; action = brew; output = hot coffee. You press one button instead of rebuilding the machine every morning.

### 3. Project Example
In `src/cleaning/clean_data.py`, `clean_and_engineer_features(raw_df)` takes the raw DataFrame and returns both the cleaned DataFrame and a data quality dictionary.

### 4. Actual Code Used (`src/data_loading/load_data.py`)
```python
def select_reproducible_working_sample(
    df: pd.DataFrame,
    target_rows: int = TARGET_WORKING_ROWS,
    random_seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    ...
    return working_df
```

### 5. Why We Used It
Functions prevent copy-pasted code, make automated testing (`pytest`) possible, and keep `run_pipeline.py` readable like a clean checklist.

### 6. Interview Q&A
- **Q1: What is the difference between `print()` and `return` inside a function?**  
  **A:** `print()` only displays text on screen; `return` hands the actual result back to the caller so the rest of the program can use it.
- **Q2: What are default arguments (`random_seed: int = RANDOM_SEED`)?**  
  **A:** Fallback values used if the caller doesn't pass that argument explicitly.

---

## 3. Pandas & DataFrames

### 1. Simple English
**Pandas** is Python's spreadsheet/table superpower. A **DataFrame** is a 2D table with labeled rows and columns—like an Excel sheet inside Python that can handle millions of rows in seconds.

### 2. Easy Real-Life Example
Imagine an Excel sheet of every Flipkart/Amazon item ordered in India, where you can filter, sort, and summarize 100,000 rows in less than a second.

### 3. Project Example
Our raw CSV (`165,157` rows × `56` columns) is loaded into a Pandas DataFrame and later filtered to `100,000` working rows.

### 4. Actual Code Used (`src/data_loading/load_data.py`)
```python
chunks = pd.read_csv(target_path, chunksize=50000, low_memory=False)
df = pd.concat(chunks, ignore_index=True)
```

### 5. Why We Used It
Reading with `chunksize=50000` avoids loading giant CSV files in a single memory spike and gives us clean, vectorized table operations.

### 6. Interview Q&A
- **Q1: What is the difference between a Pandas Series and a DataFrame?**  
  **A:** A Series is a single 1D column; a DataFrame is a 2D table made of multiple Series sharing an index.
- **Q2: Why use `low_memory=False` in `pd.read_csv`?**  
  **A:** It tells Pandas to read full column blocks before guessing data types, avoiding mixed-type warnings on columns like `sale_event` that are mostly empty.

---

## 4. NumPy

### 1. Simple English
**NumPy** is Python's fast math engine underneath Pandas. It handles arrays, fast vectorized `if/else` math, and reproducible random number generators.

### 2. Easy Real-Life Example
Instead of adding 5% tax to 100,000 prices one-by-one in a slow loop, NumPy applies the math to all 100,000 numbers at once in C-speed.

### 3. Project Example
We used NumPy in two critical places: (1) shuffling `order_id`s deterministically (`np.random.default_rng(42)`), and (2) vectorized `np.where()` to calculate `gross_delivered_value` and `approved_refund_amount`.

### 4. Actual Code Used (`src/cleaning/clean_data.py`)
```python
df["gross_delivered_value"] = np.where(
    df["item_status"].isin(["Delivered", "Returned"]), df["item_total"], 0.0
)
```

### 5. Why We Used It
`np.where()` is dramatically faster and cleaner than writing a Python `for` loop across 100,000 rows.

### 6. Interview Q&A
- **Q1: Why is vectorization in NumPy/Pandas faster than Python `for` loops?**  
  **A:** Vectorized operations run compiled C loops on contiguous arrays without Python's per-row object overhead.
- **Q2: Why pass `random_seed=42` to `np.random.default_rng(42)`?**  
  **A:** It makes random sampling 100% reproducible so anyone re-running the script gets the exact same 54,519 orders.

---

## 5. Data Cleaning & Missing Values

### 1. Simple English
**Data cleaning** means fixing messy text, converting dates, choosing proper data types, and understanding *why* values are missing (`NaN` / `NaT`) before deciding whether to fill, drop, or keep them.

### 2. Easy Real-Life Example
If a form leaves "Reason for Return" blank on orders that were *never returned*, that blank is **not an error**—deleting those rows would delete 87% of your healthy sales!

### 3. Project Example
In our dataset, `sale_event` is missing on `78,008` regular-day rows, `shipped_datetime` is missing on `4,312` cancelled rows, and `return_id` is missing on `87,464` non-returned rows.

### 4. Actual Code Used (`src/cleaning/clean_data.py`)
```python
df[col] = pd.to_datetime(df[col], errors="coerce")
df["review_rating"] = df["review_rating"].astype("Int64")
df["sale_event_clean"] = df["sale_event"].fillna("Regular / Non-Sale Day")
```

### 5. Why We Used It
We kept structural `NULL`s accurate for dates and returns, used nullable `Int64` so missing integers don't turn into decimals (`4.0`), and added `sale_event_clean` for clean grouping.

### 6. Interview Q&A
- **Q1: Should you always drop rows with missing values (`dropna()`)?**  
  **A:** Never blindly! First inspect *why* values are missing. Dropping rows with missing `return_id` would destroy all non-returned sales data.
- **Q2: What does `errors="coerce"` do in `pd.to_datetime`?**  
  **A:** Invalid or unparseable dates become `NaT` (Not a Time) instead of crashing the pipeline.

---

## 6. Duplicate Detection & Grain Integrity

### 1. Simple English
**Duplicates** happen when the exact same record or ID appears more than once, which silently inflates revenue and counts.

### 2. Easy Real-Life Example
If an invoice has 3 items (shirt, shoes, belt) and you count the invoice's ₹5,000 total 3 times, your revenue looks like ₹15,000 instead of ₹5,000!

### 3. Project Example
In our project, each row is an *item* (`order_id + order_item_id`), NOT an order. We verified `0` exact duplicates and `0` duplicate `(order_id, order_item_id)` pairs, AND deduplicated `orders_df = df.drop_duplicates(subset=["order_id"])` before computing `order_value` KPIs.

### 4. Actual Code Used (`src/analysis/eda.py`)
```python
orders_df = df.drop_duplicates(subset=["order_id"]).copy()
gross_order_value = float(orders_df["order_value"].sum())
```

### 5. Why We Used It
Deduplicating by `order_id` guarantees we never double-count multi-item orders when calculating Total Orders, Gross Order Value, or AOV.

### 6. Interview Q&A
- **Q1: What is the difference between `df.duplicated().sum()` and `df.duplicated(subset=['order_id', 'order_item_id']).sum()`?**  
  **A:** The first checks if *all 56 columns* match identically; the second checks whether the primary key itself is duplicated.
- **Q2: Why did you sample by `order_id` instead of `df.sample(100000)`?**  
  **A:** `df.sample(100000)` would split multi-item orders across the train/sample boundary, breaking `SUM(item_total) == order_value`.

---

## 7. GroupBy & Merge

### 1. Simple English
- **`groupby()`** splits a table into groups (e.g., by `category`), computes a summary (`sum`, `mean`, `count`), and combines the results.
- **`merge()`** joins two tables horizontally using a matching key column (just like SQL `JOIN` or Excel `VLOOKUP`).

### 2. Easy Real-Life Example
- `groupby`: Counting total grocery spend per month from a list of receipts.
- `merge`: Combining a table of monthly order totals with a table of monthly item returns on `order_year_month`.

### 3. Project Example
In `src/analysis/eda.py`, we group `orders_df` by `order_year_month` for order totals, group `df` by `order_year_month` for item returns, and `merge()` them on `order_year_month`.

### 4. Actual Code Used (`src/analysis/eda.py`)
```python
monthly_trends = monthly_orders.merge(monthly_items, on="order_year_month").sort_values(
    "order_year_month"
)
```

### 5. Why We Used It
Because order totals and item counts live at two different grains, aggregating each grain separately and merging afterward guarantees zero double-counting.

### 6. Interview Q&A
- **Q1: What does `nunique()` do inside `.agg()`?**  
  **A:** It counts distinct unique values (e.g., unique `customer_id`s per state).
- **Q2: What is the default join type of `pd.DataFrame.merge()`?**  
  **A:** `how="inner"`. You can pass `how="left"` when you want to keep unmatched rows from the left DataFrame.

---

## 8. Exploratory Data Analysis (EDA), Visualization & ETL

### 1. Simple English
- **ETL (Extract, Transform, Load):** Pulling raw data (`data/raw/`), cleaning/enriching it (`src/cleaning/`), and saving clean tables (`data/processed/` & MySQL).
- **EDA:** Exploring the cleaned data with numbers and summary tables to discover real patterns and anomalies.
- **Visualization:** Turning numbers into clear charts (`Matplotlib` & `Seaborn`) so humans see trends in 3 seconds.

### 2. Easy Real-Life Example
- **ETL:** Washing, chopping, and organizing raw vegetables into labeled prep containers.
- **EDA & Visualization:** Tasting the dish and plating it cleanly so guests immediately enjoy it.

### 3. Project Example
`run_pipeline.py` runs the full ETL → EDA (`eda_summary.json`) → 6 Seaborn/Matplotlib PNG charts (`reports/figures/`) → 5 Tableau CSV exports (`data/tableau_exports/`).

### 4. Actual Code Used (`src/visualization/charts.py`)
```python
ax1.barh(cat_rev["category"], cat_rev["revenue"] / 1e7, color=PRIMARY_NAVY)
ax1.set_title("Gross Item Revenue by Category (INR Crores)")
```

### 5. Why We Used It
Visualizing side-by-side (`02_category_revenue_and_return_rate.png`) immediately reveals our core business story: `Mobiles` & `Electronics` dominate revenue (`76%`) while `Fashion` & `Footwear` dominate returns (`21.7%–25.3%`).

### 6. Interview Q&A
- **Q1: Why use horizontal bar charts (`barh`) for categories and states?**  
  **A:** Long category names like `"Beauty & Personal Care"` read cleanly horizontally without angled or overlapping x-axis text.
- **Q2: What is the difference between Matplotlib and Seaborn?**  
  **A:** Matplotlib is the foundational plotting library giving fine-grained control (`subplots`, dual axes, label annotations); Seaborn sits on top of Matplotlib to provide cleaner statistical defaults and themes.
