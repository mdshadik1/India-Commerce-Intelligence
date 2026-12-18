"""Automated validation tests for India Commerce Intelligence 360."""

import json
import sqlite3
from pathlib import Path
import pandas as pd
import pytest

from src.config import RAW_DATA_DIR, PROCESSED_DATA_DIR, TABLEAU_EXPORTS_DIR, REPORTS_DIR
from src.data_loading.load_data import load_raw_dataset, select_reproducible_working_sample
from src.cleaning.clean_data import clean_and_engineer_features, split_normalized_tables


def test_raw_dataset_preserved():
    raw_file = RAW_DATA_DIR / "india_ecommerce_orders_returns.csv"
    assert raw_file.exists(), "Original raw CSV must be preserved in data/raw/"
    df = pd.read_csv(raw_file, usecols=["order_id", "order_item_id"])
    assert len(df) == 165157
    assert df["order_id"].nunique() == 90000


def test_reproducible_order_intact_sampling():
    raw_df = load_raw_dataset()
    sample_a = select_reproducible_working_sample(raw_df, target_rows=100000, random_seed=42)
    sample_b = select_reproducible_working_sample(raw_df, target_rows=100000, random_seed=42)

    assert len(sample_a) == 100000
    assert sample_a["order_id"].nunique() == 54519
    assert sample_a["order_id"].equals(sample_b["order_id"])

    # Verify zero split orders: row count per order must equal items_count
    order_check = sample_a.groupby("order_id").agg(
        actual_rows=("order_item_id", "count"),
        items_count=("items_count", "first"),
        sum_item_total=("item_total", "sum"),
        order_value=("order_value", "first"),
    )
    assert (order_check["actual_rows"] == order_check["items_count"]).all()
    assert ((order_check["sum_item_total"] - order_check["order_value"]).abs() < 0.01).all()


def test_cleaning_and_consistency_checks():
    working_df = pd.read_csv(PROCESSED_DATA_DIR / "india_commerce_working_cleaned.csv", low_memory=False)
    assert len(working_df) == 100000
    assert working_df.duplicated(subset=["order_id", "order_item_id"]).sum() == 0

    quality = json.loads((REPORTS_DIR / "data_quality_summary.json").read_text(encoding="utf-8"))
    for check_name, violation_count in quality["consistency_checks"].items():
        assert violation_count == 0, f"Consistency check failed: {check_name}={violation_count}"


def test_normalized_mysql_tables_pk_fk_integrity():
    mysql_dir = PROCESSED_DATA_DIR / "mysql_tables"
    geo = pd.read_csv(mysql_dir / "geography.csv")
    cust = pd.read_csv(mysql_dir / "customers.csv")
    sellers = pd.read_csv(mysql_dir / "sellers.csv")
    prod = pd.read_csv(mysql_dir / "products.csv")
    orders = pd.read_csv(mysql_dir / "orders.csv")
    items = pd.read_csv(mysql_dir / "order_items.csv")
    returns = pd.read_csv(mysql_dir / "returns.csv")

    # Primary Key uniqueness
    assert geo["geography_id"].is_unique
    assert cust["customer_id"].is_unique
    assert sellers["seller_id"].is_unique
    assert prod["product_id"].is_unique
    assert orders["order_id"].is_unique
    assert items.duplicated(subset=["order_id", "order_item_id"]).sum() == 0
    assert returns["return_id"].is_unique

    # Foreign Key referential integrity
    assert set(cust["geography_id"]).issubset(set(geo["geography_id"]))
    assert set(prod["seller_id"]).issubset(set(sellers["seller_id"]))
    assert set(orders["customer_id"]).issubset(set(cust["customer_id"]))
    assert set(items["order_id"]).issubset(set(orders["order_id"]))
    assert set(items["product_id"]).issubset(set(prod["product_id"]))

    item_keys = set(zip(items["order_id"], items["order_item_id"]))
    return_keys = set(zip(returns["order_id"], returns["order_item_id"]))
    assert return_keys.issubset(item_keys)


def test_sql_reconciliation_via_sqlite():
    """Verify SQL aggregation logic against EDA JSON totals using an in-memory SQLite DB."""
    mysql_dir = PROCESSED_DATA_DIR / "mysql_tables"
    conn = sqlite3.connect(":memory:")
    for tbl in ["geography", "customers", "sellers", "products", "orders", "order_items", "returns"]:
        pd.read_csv(mysql_dir / f"{tbl}.csv", low_memory=False).to_sql(tbl, conn, index=False)

    eda = json.loads((REPORTS_DIR / "eda_summary.json").read_text(encoding="utf-8"))
    kpis = eda["kpis"]

    row = conn.execute(
        """
        WITH order_kpis AS (
            SELECT COUNT(*) AS total_orders,
                   ROUND(SUM(order_value), 2) AS gross_order_value,
                   ROUND(AVG(order_value), 2) AS aov
            FROM orders
        ),
        item_kpis AS (
            SELECT COUNT(*) AS total_items,
                   SUM(quantity) AS total_units,
                   ROUND(SUM(net_realized_item_value), 2) AS net_revenue,
                   SUM(CASE WHEN is_returned = 1 THEN 1 ELSE 0 END) AS returned_items
            FROM order_items
        )
        SELECT ok.total_orders, ok.gross_order_value, ok.aov,
               ik.total_items, ik.total_units, ik.net_revenue, ik.returned_items
        FROM order_kpis ok CROSS JOIN item_kpis ik
        """
    ).fetchone()

    assert row[0] == kpis["total_orders"]
    assert row[1] == kpis["gross_order_value_inr"]
    assert row[2] == kpis["average_order_value_gross_inr"]
    assert row[3] == kpis["total_item_rows"]
    assert row[4] == kpis["total_units_quantity"]
    assert row[5] == kpis["net_realized_item_revenue_inr"]
    assert row[6] == kpis["returned_items_count"]
    conn.close()


def test_tableau_exports_and_figures_exist():
    orders_tb = pd.read_csv(TABLEAU_EXPORTS_DIR / "tableau_orders_summary.csv")
    items_tb = pd.read_csv(TABLEAU_EXPORTS_DIR / "tableau_order_items_detail.csv", low_memory=False)
    returns_tb = pd.read_csv(TABLEAU_EXPORTS_DIR / "tableau_returns_intelligence.csv")

    assert len(orders_tb) == 54519 and orders_tb["order_id"].is_unique
    assert len(items_tb) == 100000 and items_tb.duplicated(subset=["order_id", "order_item_id"]).sum() == 0
    assert len(returns_tb) == 12536 and returns_tb["return_id"].is_unique

    figures = list((REPORTS_DIR / "figures").glob("*.png"))
    assert len(figures) == 6
