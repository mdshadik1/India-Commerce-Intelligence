"""Data cleaning, validation, feature engineering, and data quality reporting."""

from pathlib import Path
from typing import Dict, Any, Tuple
import numpy as np
import pandas as pd

from src.config import PROCESSED_DATA_DIR, REPORTS_DIR
from src.logger import get_logger

logger = get_logger(__name__)

DATETIME_COLS = [
    "order_datetime",
    "signup_date",
    "shipped_datetime",
    "delivered_datetime",
    "return_requested_date",
]

TEXT_STANDARDIZE_COLS = [
    "gender",
    "city",
    "state",
    "region",
    "city_tier",
    "sale_event",
    "device",
    "payment_method",
    "category",
    "sub_category",
    "brand",
    "fulfilled_by",
    "courier_partner",
    "order_status",
    "cancel_reason",
    "item_status",
    "return_reason",
    "return_status",
    "refund_mode",
]

BOOL_COLS = ["is_plus_member", "coupon_used", "is_size_based", "is_returned"]


def clean_and_engineer_features(raw_df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Clean raw working dataset, run consistency checks, and engineer supported features."""
    df = raw_df.copy()
    original_rows = int(len(df))
    original_orders = int(df["order_id"].nunique())

    quality_log: Dict[str, Any] = {
        "original_rows": original_rows,
        "original_orders": original_orders,
        "exact_duplicate_rows_found": int(df.duplicated().sum()),
        "order_item_key_duplicates_found": int(
            df.duplicated(subset=["order_id", "order_item_id"]).sum()
        ),
        "missing_values_before": {col: int(cnt) for col, cnt in df.isna().sum().items()},
        "cleaning_operations": [],
        "consistency_checks": {},
    }

    # 1. Remove exact duplicate rows or duplicate (order_id, order_item_id) if any exist
    if quality_log["exact_duplicate_rows_found"] > 0:
        df = df.drop_duplicates().reset_index(drop=True)
        quality_log["cleaning_operations"].append(
            f"Dropped {quality_log['exact_duplicate_rows_found']} exact duplicate rows."
        )
    else:
        quality_log["cleaning_operations"].append(
            "Checked for exact duplicate rows: 0 found."
        )

    if quality_log["order_item_key_duplicates_found"] > 0:
        df = df.drop_duplicates(subset=["order_id", "order_item_id"]).reset_index(drop=True)
        quality_log["cleaning_operations"].append(
            f"Dropped {quality_log['order_item_key_duplicates_found']} duplicate (order_id, order_item_id) keys."
        )
    else:
        quality_log["cleaning_operations"].append(
            "Verified composite key (order_id, order_item_id) uniqueness: 0 duplicates."
        )

    # 2. Standardize text columns (strip whitespace; preserve NaN for structural nulls)
    for col in TEXT_STANDARDIZE_COLS:
        if col in df.columns:
            mask = df[col].notna()
            df.loc[mask, col] = df.loc[mask, col].astype(str).str.strip()
    # Replace empty strings with NaN if any
    df.replace("", np.nan, inplace=True)
    quality_log["cleaning_operations"].append(
        f"Trimmed whitespace and normalized empty strings across {len(TEXT_STANDARDIZE_COLS)} text columns."
    )

    # 3. Parse datetime columns safely
    for col in DATETIME_COLS:
        df[col] = pd.to_datetime(df[col], errors="coerce")
    quality_log["cleaning_operations"].append(
        f"Converted {len(DATETIME_COLS)} date/timestamp columns to datetime64."
    )

    # 4. Enforce boolean and nullable integer/numeric dtypes
    for col in BOOL_COLS:
        df[col] = df[col].astype(bool)

    df["is_late_delivery_flag"] = df["is_late_delivery"].astype("Int64")
    df["review_rating"] = df["review_rating"].astype("Int64")
    df["actual_delivery_days"] = df["actual_delivery_days"].astype("Int64")
    df["days_to_return"] = df["days_to_return"].astype("Int64")
    df["refund_days"] = df["refund_days"].astype("Int64")
    quality_log["cleaning_operations"].append(
        "Standardized boolean flags and nullable integer columns (Int64) for delivery days, ratings, and return days."
    )

    # 5. Consistency & invalid value checks
    invalid_age = int(((df["age"] < 15) | (df["age"] > 100)).sum())
    invalid_qty = int((df["quantity"] <= 0).sum())
    invalid_prices = int(((df["mrp"] <= 0) | (df["selling_price"] <= 0) | (df["item_total"] <= 0)).sum())
    selling_gt_mrp = int((df["selling_price"] > df["mrp"] + 0.01).sum())
    item_total_mismatch = int(
        ((df["selling_price"] * df["quantity"] - df["item_total"]).abs() > 0.01).sum()
    )

    order_check = df.groupby("order_id").agg(
        order_value=("order_value", "first"),
        sum_item_total=("item_total", "sum"),
        items_count=("items_count", "first"),
        actual_rows=("order_item_id", "count"),
    )
    order_value_mismatch = int(
        ((order_check["order_value"] - order_check["sum_item_total"]).abs() > 0.01).sum()
    )
    items_count_mismatch = int(
        (order_check["items_count"] != order_check["actual_rows"]).sum()
    )

    return_flag_mismatch = int(
        (df["is_returned"] != df["return_id"].notna()).sum()
    )
    cancelled_shipped_overlap = int(
        ((df["item_status"] == "Cancelled") & df["shipped_datetime"].notna()).sum()
    )
    rto_delivered_overlap = int(
        ((df["item_status"] == "RTO") & df["delivered_datetime"].notna()).sum()
    )

    quality_log["consistency_checks"] = {
        "invalid_age_lt15_or_gt100": invalid_age,
        "invalid_quantity_le0": invalid_qty,
        "invalid_price_le0": invalid_prices,
        "selling_price_exceeds_mrp": selling_gt_mrp,
        "item_total_formula_mismatches": item_total_mismatch,
        "order_value_vs_sum_item_total_mismatches": order_value_mismatch,
        "items_count_vs_row_count_mismatches": items_count_mismatch,
        "is_returned_vs_return_id_mismatches": return_flag_mismatch,
        "cancelled_items_with_shipped_date": cancelled_shipped_overlap,
        "rto_items_with_delivered_date": rto_delivered_overlap,
    }

    # 6. Meaningful handling of structural NULLs for analytical convenience
    # Keep raw NULLs intact in normalized tables, add clean analytical label columns
    df["sale_event_clean"] = df["sale_event"].fillna("Regular / Non-Sale Day")
    df["is_sale_event_order"] = df["sale_event"].notna()
    quality_log["cleaning_operations"].append(
        "Created `sale_event_clean` ('Regular / Non-Sale Day' for non-sale orders) while preserving structural NULLs in `sale_event`."
    )

    # 7. Feature engineering (strictly derived from existing reliable columns; no fabricated profit/cost)
    df["order_date"] = df["order_datetime"].dt.date
    df["order_year"] = df["order_datetime"].dt.year
    df["order_month"] = df["order_datetime"].dt.month
    df["order_year_month"] = df["order_datetime"].dt.to_period("M").astype(str)
    df["order_quarter"] = df["order_datetime"].dt.to_period("Q").astype(str)
    df["order_day_of_week"] = df["order_datetime"].dt.day_name()
    df["order_hour"] = df["order_datetime"].dt.hour

    # Age bands
    df["age_group"] = pd.cut(
        df["age"],
        bins=[17, 24, 34, 44, 54, 100],
        labels=["18-24", "25-34", "35-44", "45-54", "55+"],
    ).astype(str)

    # Item-level discount amount (MRP - Selling Price) * quantity
    df["unit_discount_amount"] = (df["mrp"] - df["selling_price"]).round(2)
    df["total_mrp_value"] = (df["mrp"] * df["quantity"]).round(2)
    df["item_discount_amount"] = (df["total_mrp_value"] - df["item_total"]).round(2)

    # Discount tier bucket
    df["discount_band"] = pd.cut(
        df["discount_pct"],
        bins=[-0.01, 0.0, 20.0, 40.0, 60.0, 100.0],
        labels=["0% (No Discount)", "1-20%", "21-40%", "41-60%", "60%+"],
    ).astype(str)

    # Status flags
    df["is_cancelled"] = df["item_status"] == "Cancelled"
    df["is_rto"] = df["item_status"] == "RTO"
    df["is_fulfilled_successfully"] = df["item_status"] == "Delivered"
    df["is_approved_return"] = df["return_status"] == "Approved"

    # Delivery variance (actual - promised days), where delivered
    df["delivery_delay_days"] = (
        df["actual_delivery_days"] - df["promised_delivery_days"]
    ).astype("Int64")

    # Gross vs Net realized item revenue (after cancellations, RTO, and approved refunds)
    # Note: We NEVER calculate profit because product cost / COGS is not in the dataset.
    df["gross_delivered_value"] = np.where(
        df["item_status"].isin(["Delivered", "Returned"]), df["item_total"], 0.0
    )
    df["approved_refund_amount"] = np.where(
        df["return_status"] == "Approved", df["refund_amount"].fillna(0.0), 0.0
    )
    df["net_realized_item_value"] = (
        df["gross_delivered_value"] - df["approved_refund_amount"]
    ).round(2)

    quality_log["cleaning_operations"].append(
        "Engineered time features, age_group, discount_band, delivery_delay_days, and net_realized_item_value (without assuming unknown COGS/profit)."
    )

    quality_log["final_rows"] = int(len(df))
    quality_log["final_orders"] = int(df["order_id"].nunique())
    quality_log["missing_values_after_structural_summary"] = {
        col: int(cnt) for col, cnt in df.isna().sum().items() if cnt > 0
    }

    return df, quality_log


def split_normalized_tables(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Normalize the flat order-item DataFrame into 3NF relational tables for MySQL & analysis."""
    geography = (
        df[["city", "state", "region", "city_tier"]]
        .drop_duplicates(subset=["city"])
        .sort_values(["state", "city"])
        .reset_index(drop=True)
    )
    geography.insert(0, "geography_id", range(1, len(geography) + 1))

    city_to_geo = dict(zip(geography["city"], geography["geography_id"]))

    customers = (
        df[["customer_id", "gender", "age", "age_group", "city", "signup_date", "is_plus_member"]]
        .drop_duplicates(subset=["customer_id"])
        .copy()
    )
    customers["geography_id"] = customers["city"].map(city_to_geo)
    customers = customers[
        ["customer_id", "gender", "age", "age_group", "geography_id", "signup_date", "is_plus_member"]
    ].sort_values("customer_id").reset_index(drop=True)

    sellers = (
        df[["seller_id", "seller_rating"]]
        .drop_duplicates(subset=["seller_id"])
        .sort_values("seller_id")
        .reset_index(drop=True)
    )

    products = (
        df[
            [
                "product_id",
                "category",
                "sub_category",
                "brand",
                "is_size_based",
                "mrp",
                "product_avg_rating",
                "product_rating_count",
                "seller_id",
                "fulfilled_by",
            ]
        ]
        .drop_duplicates(subset=["product_id"])
        .sort_values("product_id")
        .reset_index(drop=True)
    )

    orders = (
        df[
            [
                "order_id",
                "order_datetime",
                "customer_id",
                "sale_event",
                "sale_event_clean",
                "device",
                "payment_method",
                "coupon_used",
                "coupon_discount",
                "shipping_fee",
                "cod_fee",
                "items_count",
                "order_value",
                "amount_paid",
                "courier_partner",
                "promised_delivery_days",
                "shipped_datetime",
                "delivered_datetime",
                "actual_delivery_days",
                "is_late_delivery_flag",
                "delivery_delay_days",
                "order_status",
                "cancel_reason",
            ]
        ]
        .drop_duplicates(subset=["order_id"])
        .rename(columns={"is_late_delivery_flag": "is_late_delivery"})
        .sort_values(["order_datetime", "order_id"])
        .reset_index(drop=True)
    )

    order_items = (
        df[
            [
                "order_id",
                "order_item_id",
                "product_id",
                "quantity",
                "discount_pct",
                "discount_band",
                "selling_price",
                "item_total",
                "item_discount_amount",
                "item_status",
                "is_returned",
                "review_rating",
                "gross_delivered_value",
                "net_realized_item_value",
            ]
        ]
        .sort_values(["order_id", "order_item_id"])
        .reset_index(drop=True)
    )

    returns = (
        df[df["is_returned"]]
        [
            [
                "return_id",
                "order_id",
                "order_item_id",
                "return_requested_date",
                "days_to_return",
                "return_reason",
                "return_status",
                "refund_mode",
                "refund_amount",
                "refund_days",
            ]
        ]
        .drop_duplicates(subset=["return_id"])
        .sort_values("return_id")
        .reset_index(drop=True)
    )

    return {
        "geography": geography,
        "customers": customers,
        "sellers": sellers,
        "products": products,
        "orders": orders,
        "order_items": order_items,
        "returns": returns,
    }


def save_processed_outputs(
    clean_df: pd.DataFrame,
    tables: Dict[str, pd.DataFrame],
    processed_dir: Path = PROCESSED_DATA_DIR,
) -> None:
    """Persist cleaned flat dataset and normalized relational CSVs."""
    processed_dir.mkdir(parents=True, exist_ok=True)
    mysql_dir = processed_dir / "mysql_tables"
    mysql_dir.mkdir(parents=True, exist_ok=True)

    clean_path = processed_dir / "india_commerce_working_cleaned.csv"
    clean_df.to_csv(clean_path, index=False)
    logger.info("Saved cleaned working dataset (%d rows) to %s", len(clean_df), clean_path)

    for name, table_df in tables.items():
        table_path = mysql_dir / f"{name}.csv"
        table_df.to_csv(table_path, index=False)
        logger.info("Saved normalized table '%s' (%d rows) to %s", name, len(table_df), table_path)
