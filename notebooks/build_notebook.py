"""Helper to generate a clean, valid Jupyter notebook without shell escaping issues."""

import nbformat as nbf
from pathlib import Path


def build_notebook() -> None:
    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# India Commerce Intelligence 360 — Exploratory Data Analysis Notebook\n\n"
            "**Dataset:** `abirambharathisa/india-e-commerce-orders-and-returns-2024-2026` (Synthetic Indian Marketplace Dataset, CC0 License)  \n"
            "**Working Sample:** 54,519 complete orders / 100,000 line items (reproducibly sampled by `order_id` with `RANDOM_SEED = 42` from 165,157 raw rows).\n\n"
            "> **Important Authenticity Note:** This dataset is synthetically generated to mirror Indian e-commerce patterns (festive spikes, COD RTOs, apparel sizing returns). It does not represent real proprietary company transactions."
        ),
        nbf.v4.new_code_cell(
            "import pandas as pd\n"
            "import numpy as np\n"
            "import matplotlib.pyplot as plt\n"
            "import seaborn as sns\n\n"
            "pd.set_option('display.max_columns', 60)\n"
            "pd.set_option('display.float_format', lambda x: f'{x:,.2f}')\n\n"
            "df = pd.read_csv('../data/processed/india_commerce_working_cleaned.csv', low_memory=False)\n"
            "orders_df = df.drop_duplicates(subset=['order_id']).copy()\n"
            "print(f'Working item rows: {len(df):,} | Complete orders: {len(orders_df):,} | Columns: {df.shape[1]}')"
        ),
        nbf.v4.new_markdown_cell("## 1. Headline KPIs (Order-Level vs Item-Level Grain)"),
        nbf.v4.new_code_cell(
            "kpis = {\n"
            "    'Total Orders': len(orders_df),\n"
            "    'Total Item Rows': len(df),\n"
            "    'Total Units Sold': int(df['quantity'].sum()),\n"
            "    'Gross Order Value (INR)': orders_df['order_value'].sum(),\n"
            "    'Average Order Value (INR)': orders_df['order_value'].mean(),\n"
            "    'Net Realized Item Revenue (INR)': df['net_realized_item_value'].sum(),\n"
            "    'Approved Refunds (INR)': df['approved_refund_amount'].sum(),\n"
            "    'Item Return Rate (%)': df['is_returned'].mean() * 100,\n"
            "    'Late Delivery Rate (%)': orders_df['is_late_delivery_flag'].dropna().mean() * 100,\n"
            "}\n"
            "pd.Series(kpis).to_frame(name='Value')"
        ),
        nbf.v4.new_markdown_cell("## 2. Category Revenue vs Return Rate"),
        nbf.v4.new_code_cell(
            "cat_summary = (\n"
            "    df.groupby('category')\n"
            "    .agg(\n"
            "        items=('order_item_id', 'count'),\n"
            "        units=('quantity', 'sum'),\n"
            "        gross_revenue=('item_total', 'sum'),\n"
            "        net_revenue=('net_realized_item_value', 'sum'),\n"
            "        return_rate_pct=('is_returned', lambda s: s.mean() * 100),\n"
            "        avg_discount_pct=('discount_pct', 'mean')\n"
            "    )\n"
            "    .sort_values('gross_revenue', ascending=False)\n"
            ")\n"
            "cat_summary"
        ),
        nbf.v4.new_markdown_cell("## 3. Discount Band Impact on Return Rates"),
        nbf.v4.new_code_cell(
            "band_order = ['0% (No Discount)', '1-20%', '21-40%', '41-60%', '60%+']\n"
            "disc_summary = (\n"
            "    df.groupby('discount_band')\n"
            "    .agg(items=('order_item_id', 'count'), return_rate_pct=('is_returned', lambda s: s.mean() * 100))\n"
            "    .reindex(band_order)\n"
            ")\n"
            "disc_summary"
        ),
        nbf.v4.new_markdown_cell("## 4. Payment Method & COD RTO Risk"),
        nbf.v4.new_code_cell(
            "pay_summary = (\n"
            "    orders_df.groupby('payment_method')\n"
            "    .agg(\n"
            "        orders=('order_id', 'count'),\n"
            "        gross_order_value=('order_value', 'sum'),\n"
            "        aov=('order_value', 'mean'),\n"
            "        rto_orders=('order_status', lambda s: (s == 'RTO (Returned to Origin)').sum()),\n"
            "        rto_rate_pct=('order_status', lambda s: (s == 'RTO (Returned to Origin)').mean() * 100)\n"
            "    )\n"
            "    .sort_values('orders', ascending=False)\n"
            ")\n"
            "pay_summary"
        ),
        nbf.v4.new_markdown_cell("## 5. Regional & City-Tier Logistics Performance"),
        nbf.v4.new_code_cell(
            "tier_summary = (\n"
            "    orders_df.groupby('city_tier')\n"
            "    .agg(\n"
            "        orders=('order_id', 'count'),\n"
            "        gross_order_value=('order_value', 'sum'),\n"
            "        avg_delivery_days=('actual_delivery_days', 'mean'),\n"
            "        late_delivery_rate_pct=('is_late_delivery_flag', lambda s: s.dropna().mean() * 100)\n"
            "    )\n"
            ")\n"
            "tier_summary"
        ),
    ]
    nb["cells"] = cells
    out_path = Path("notebooks/01_india_commerce_eda_and_pipeline.ipynb")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, out_path)
    print(f"Wrote clean notebook: {out_path}")


if __name__ == "__main__":
    build_notebook()
