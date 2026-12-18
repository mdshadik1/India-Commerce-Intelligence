"""Export clean, grain-safe Tableau-ready CSV files into data/tableau_exports/."""

from pathlib import Path
from typing import Dict
import pandas as pd

from src.config import TABLEAU_EXPORTS_DIR
from src.logger import get_logger

logger = get_logger(__name__)


def export_tableau_datasets(
    df: pd.DataFrame, output_dir: Path = TABLEAU_EXPORTS_DIR
) -> Dict[str, Path]:
    """Export grain-safe CSV datasets tailored for the 4 Tableau dashboards."""
    output_dir.mkdir(parents=True, exist_ok=True)
    exported: Dict[str, Path] = {}

    # 1. Order-level dataset (Dashboard 1: Executive Overview & Dashboard 4: Regional/Ops)
    orders_df = (
        df.drop_duplicates(subset=["order_id"])
        [
            [
                "order_id",
                "order_datetime",
                "order_date",
                "order_year",
                "order_month",
                "order_year_month",
                "order_quarter",
                "customer_id",
                "gender",
                "age",
                "age_group",
                "is_plus_member",
                "city",
                "state",
                "region",
                "city_tier",
                "sale_event_clean",
                "is_sale_event_order",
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
                "actual_delivery_days",
                "delivery_delay_days",
                "is_late_delivery_flag",
                "order_status",
                "cancel_reason",
            ]
        ]
        .rename(columns={"is_late_delivery_flag": "is_late_delivery"})
        .sort_values(["order_datetime", "order_id"])
        .reset_index(drop=True)
    )
    p_orders = output_dir / "tableau_orders_summary.csv"
    orders_df.to_csv(p_orders, index=False)
    exported["orders_summary"] = p_orders

    # 2. Item-level dataset (Dashboard 2: Product Intelligence & Dashboard 3: Returns)
    items_df = (
        df[
            [
                "order_id",
                "order_item_id",
                "order_date",
                "order_year",
                "order_month",
                "order_year_month",
                "customer_id",
                "city",
                "state",
                "region",
                "city_tier",
                "sale_event_clean",
                "payment_method",
                "product_id",
                "category",
                "sub_category",
                "brand",
                "is_size_based",
                "product_avg_rating",
                "seller_id",
                "seller_rating",
                "fulfilled_by",
                "quantity",
                "mrp",
                "discount_pct",
                "discount_band",
                "selling_price",
                "item_total",
                "item_discount_amount",
                "gross_delivered_value",
                "approved_refund_amount",
                "net_realized_item_value",
                "item_status",
                "is_returned",
                "review_rating",
                "return_id",
                "return_requested_date",
                "days_to_return",
                "return_reason",
                "return_status",
                "refund_mode",
                "refund_amount",
                "refund_days",
            ]
        ]
        .sort_values(["order_date", "order_id", "order_item_id"])
        .reset_index(drop=True)
    )
    p_items = output_dir / "tableau_order_items_detail.csv"
    items_df.to_csv(p_items, index=False)
    exported["order_items_detail"] = p_items

    # 3. Returns-focused dataset (Dashboard 3: Returns Intelligence)
    returns_df = items_df[items_df["is_returned"]].copy()
    p_returns = output_dir / "tableau_returns_intelligence.csv"
    returns_df.to_csv(p_returns, index=False)
    exported["returns_intelligence"] = p_returns

    # 4. Pre-aggregated Monthly KPIs (validation & quick executive trends)
    monthly_orders = orders_df.groupby("order_year_month").agg(
        total_orders=("order_id", "count"),
        gross_order_value=("order_value", "sum"),
        total_amount_paid=("amount_paid", "sum"),
        avg_order_value=("order_value", "mean"),
    )
    monthly_items = items_df.groupby("order_year_month").agg(
        total_items=("order_item_id", "count"),
        total_units=("quantity", "sum"),
        returned_items=("is_returned", "sum"),
        approved_refunds=("approved_refund_amount", "sum"),
        net_realized_revenue=("net_realized_item_value", "sum"),
    )
    monthly_kpis = monthly_orders.join(monthly_items).reset_index()
    monthly_kpis["item_return_rate_pct"] = (
        monthly_kpis["returned_items"] / monthly_kpis["total_items"] * 100
    ).round(2)
    p_monthly = output_dir / "tableau_monthly_kpis.csv"
    monthly_kpis.to_csv(p_monthly, index=False)
    exported["monthly_kpis"] = p_monthly

    # 5. Pre-aggregated Geography Summary (Dashboard 4: Regional & Operations)
    geo_orders = orders_df.groupby(["region", "state", "city", "city_tier"]).agg(
        total_orders=("order_id", "count"),
        unique_customers=("customer_id", "nunique"),
        gross_order_value=("order_value", "sum"),
        avg_order_value=("order_value", "mean"),
        avg_delivery_days=("actual_delivery_days", "mean"),
        late_delivery_rate_pct=("is_late_delivery", lambda s: s.dropna().mean() * 100),
    )
    geo_items = items_df.groupby(["region", "state", "city", "city_tier"]).agg(
        total_items=("order_item_id", "count"),
        returned_items=("is_returned", "sum"),
    )
    geo_summary = geo_orders.join(geo_items).reset_index()
    geo_summary["item_return_rate_pct"] = (
        geo_summary["returned_items"] / geo_summary["total_items"] * 100
    ).round(2)
    p_geo = output_dir / "tableau_geography_summary.csv"
    geo_summary.to_csv(p_geo, index=False)
    exported["geography_summary"] = p_geo

    for name, path in exported.items():
        logger.info("Exported Tableau dataset '%s' to %s", name, path)

    return exported
