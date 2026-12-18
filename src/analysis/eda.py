"""Exploratory Data Analysis (EDA) module for India Commerce Intelligence 360.

All metrics are computed directly from the cleaned working dataset with strict
respect for grain (order-level vs item-level) to prevent double-counting.
"""

import json
from pathlib import Path
from typing import Dict, Any
import pandas as pd

from src.config import REPORTS_DIR
from src.logger import get_logger

logger = get_logger(__name__)


def _records(df: pd.DataFrame) -> list:
    """Convert DataFrame to JSON-serializable list of dicts."""
    return json.loads(df.to_json(orient="records"))


def run_eda(df: pd.DataFrame, output_dir: Path = REPORTS_DIR) -> Dict[str, Any]:
    """Run comprehensive EDA across orders, products, geography, logistics, and returns."""
    output_dir.mkdir(parents=True, exist_ok=True)
    logger.info("Running comprehensive EDA on %d item rows...", len(df))

    # Order-level deduplicated view (CRITICAL to avoid double-counting order_value/amount_paid)
    orders_df = df.drop_duplicates(subset=["order_id"]).copy()

    # 1. Headline KPIs
    total_orders = int(len(orders_df))
    total_items = int(len(df))
    total_units_sold = int(df["quantity"].sum())
    unique_customers = int(df["customer_id"].nunique())
    unique_products = int(df["product_id"].nunique())
    unique_sellers = int(df["seller_id"].nunique())

    gross_order_value = float(orders_df["order_value"].sum())
    total_amount_paid = float(orders_df["amount_paid"].sum())
    total_coupon_discount = float(orders_df["coupon_discount"].sum())
    total_shipping_fee = float(orders_df["shipping_fee"].sum())
    total_cod_fee = float(orders_df["cod_fee"].sum())
    aov_gross = float(orders_df["order_value"].mean())
    aov_paid = float(orders_df["amount_paid"].mean())

    gross_delivered_item_value = float(df["gross_delivered_value"].sum())
    approved_refund_total = float(df["approved_refund_amount"].sum())
    net_realized_revenue = float(df["net_realized_item_value"].sum())

    returned_items_count = int(df["is_returned"].sum())
    delivered_or_returned_items = int(df["item_status"].isin(["Delivered", "Returned"]).sum())
    overall_item_return_rate_all = float(returned_items_count / total_items * 100)
    overall_item_return_rate_delivered = float(
        returned_items_count / delivered_or_returned_items * 100
    )

    cancelled_items_count = int((df["item_status"] == "Cancelled").sum())
    rto_items_count = int((df["item_status"] == "RTO").sum())

    delivered_orders = orders_df[orders_df["actual_delivery_days"].notna()]
    avg_delivery_days = float(delivered_orders["actual_delivery_days"].mean())
    late_delivery_rate_pct = float(delivered_orders["is_late_delivery_flag"].mean() * 100)

    kpis = {
        "total_orders": total_orders,
        "total_item_rows": total_items,
        "total_units_quantity": total_units_sold,
        "unique_customers": unique_customers,
        "unique_products": unique_products,
        "unique_sellers": unique_sellers,
        "unique_cities": int(df["city"].nunique()),
        "unique_states": int(df["state"].nunique()),
        "date_min": str(df["order_datetime"].min()),
        "date_max": str(df["order_datetime"].max()),
        "gross_order_value_inr": round(gross_order_value, 2),
        "total_amount_paid_inr": round(total_amount_paid, 2),
        "total_coupon_discount_inr": round(total_coupon_discount, 2),
        "total_shipping_fee_inr": round(total_shipping_fee, 2),
        "total_cod_fee_inr": round(total_cod_fee, 2),
        "average_order_value_gross_inr": round(aov_gross, 2),
        "average_order_value_paid_inr": round(aov_paid, 2),
        "gross_delivered_item_value_inr": round(gross_delivered_item_value, 2),
        "approved_refund_total_inr": round(approved_refund_total, 2),
        "net_realized_item_revenue_inr": round(net_realized_revenue, 2),
        "returned_items_count": returned_items_count,
        "item_return_rate_pct_of_all_items": round(overall_item_return_rate_all, 2),
        "item_return_rate_pct_of_delivered": round(overall_item_return_rate_delivered, 2),
        "cancelled_items_count": cancelled_items_count,
        "cancelled_rate_pct": round(cancelled_items_count / total_items * 100, 2),
        "rto_items_count": rto_items_count,
        "rto_rate_pct": round(rto_items_count / total_items * 100, 2),
        "avg_actual_delivery_days": round(avg_delivery_days, 2),
        "late_delivery_rate_pct": round(late_delivery_rate_pct, 2),
    }

    # 2. Order Status & Item Status Breakdown
    order_status_summary = (
        orders_df.groupby("order_status")
        .agg(
            orders=("order_id", "count"),
            gross_order_value=("order_value", "sum"),
            amount_paid=("amount_paid", "sum"),
            avg_order_value=("order_value", "mean"),
        )
        .reset_index()
        .sort_values("orders", ascending=False)
    )
    order_status_summary["order_share_pct"] = (
        order_status_summary["orders"] / total_orders * 100
    ).round(2)

    item_status_summary = (
        df.groupby("item_status")
        .agg(
            items=("order_item_id", "count"),
            units=("quantity", "sum"),
            item_total_value=("item_total", "sum"),
        )
        .reset_index()
        .sort_values("items", ascending=False)
    )
    item_status_summary["item_share_pct"] = (
        item_status_summary["items"] / total_items * 100
    ).round(2)

    # 3. Monthly Trends (Order-level revenue & item-level returns)
    monthly_orders = (
        orders_df.groupby("order_year_month")
        .agg(
            orders=("order_id", "count"),
            gross_order_value=("order_value", "sum"),
            amount_paid=("amount_paid", "sum"),
            aov=("order_value", "mean"),
        )
        .reset_index()
    )
    monthly_items = (
        df.groupby("order_year_month")
        .agg(
            items=("order_item_id", "count"),
            units=("quantity", "sum"),
            net_realized_revenue=("net_realized_item_value", "sum"),
            returned_items=("is_returned", "sum"),
            approved_refunds=("approved_refund_amount", "sum"),
        )
        .reset_index()
    )
    monthly_trends = monthly_orders.merge(monthly_items, on="order_year_month").sort_values(
        "order_year_month"
    )
    monthly_trends["item_return_rate_pct"] = (
        monthly_trends["returned_items"] / monthly_trends["items"] * 100
    ).round(2)

    # 4. Category & Sub-category Performance
    category_perf = (
        df.groupby("category")
        .agg(
            orders=("order_id", "nunique"),
            items=("order_item_id", "count"),
            units=("quantity", "sum"),
            gross_item_value=("item_total", "sum"),
            net_realized_revenue=("net_realized_item_value", "sum"),
            avg_selling_price=("selling_price", "mean"),
            avg_discount_pct=("discount_pct", "mean"),
            returned_items=("is_returned", "sum"),
            approved_refunds=("approved_refund_amount", "sum"),
            avg_product_rating=("product_avg_rating", "mean"),
        )
        .reset_index()
        .sort_values("gross_item_value", ascending=False)
    )
    category_perf["return_rate_pct"] = (
        category_perf["returned_items"] / category_perf["items"] * 100
    ).round(2)
    category_perf["revenue_share_pct"] = (
        category_perf["gross_item_value"] / category_perf["gross_item_value"].sum() * 100
    ).round(2)

    sub_category_perf = (
        df.groupby(["category", "sub_category"])
        .agg(
            items=("order_item_id", "count"),
            units=("quantity", "sum"),
            gross_item_value=("item_total", "sum"),
            net_realized_revenue=("net_realized_item_value", "sum"),
            returned_items=("is_returned", "sum"),
        )
        .reset_index()
        .sort_values("gross_item_value", ascending=False)
    )
    sub_category_perf["return_rate_pct"] = (
        sub_category_perf["returned_items"] / sub_category_perf["items"] * 100
    ).round(2)

    # 5. Top Products & Brands
    top_products_by_revenue = (
        df.groupby(["product_id", "category", "sub_category", "brand"])
        .agg(
            items=("order_item_id", "count"),
            units=("quantity", "sum"),
            gross_item_value=("item_total", "sum"),
            net_realized_revenue=("net_realized_item_value", "sum"),
            returned_items=("is_returned", "sum"),
            avg_rating=("product_avg_rating", "first"),
        )
        .reset_index()
        .sort_values("gross_item_value", ascending=False)
        .head(15)
    )
    top_products_by_revenue["return_rate_pct"] = (
        top_products_by_revenue["returned_items"] / top_products_by_revenue["items"] * 100
    ).round(2)

    top_brands = (
        df.groupby("brand")
        .agg(
            items=("order_item_id", "count"),
            units=("quantity", "sum"),
            gross_item_value=("item_total", "sum"),
            returned_items=("is_returned", "sum"),
        )
        .reset_index()
        .sort_values("gross_item_value", ascending=False)
        .head(15)
    )
    top_brands["return_rate_pct"] = (
        top_brands["returned_items"] / top_brands["items"] * 100
    ).round(2)

    # 6. Geography: Region, State, City, City Tier
    region_perf = (
        orders_df.groupby("region")
        .agg(
            orders=("order_id", "count"),
            customers=("customer_id", "nunique"),
            gross_order_value=("order_value", "sum"),
            aov=("order_value", "mean"),
            late_delivery_rate_pct=("is_late_delivery_flag", lambda s: s.dropna().mean() * 100),
        )
        .reset_index()
        .sort_values("gross_order_value", ascending=False)
    )
    region_items = (
        df.groupby("region")
        .agg(items=("order_item_id", "count"), returned_items=("is_returned", "sum"))
        .reset_index()
    )
    region_perf = region_perf.merge(region_items, on="region")
    region_perf["return_rate_pct"] = (
        region_perf["returned_items"] / region_perf["items"] * 100
    ).round(2)

    state_perf = (
        orders_df.groupby(["state", "region"])
        .agg(
            orders=("order_id", "count"),
            customers=("customer_id", "nunique"),
            gross_order_value=("order_value", "sum"),
            aov=("order_value", "mean"),
            late_delivery_rate_pct=("is_late_delivery_flag", lambda s: s.dropna().mean() * 100),
        )
        .reset_index()
        .sort_values("gross_order_value", ascending=False)
    )
    state_items = (
        df.groupby("state")
        .agg(items=("order_item_id", "count"), returned_items=("is_returned", "sum"))
        .reset_index()
    )
    state_perf = state_perf.merge(state_items, on="state")
    state_perf["return_rate_pct"] = (
        state_perf["returned_items"] / state_perf["items"] * 100
    ).round(2)

    city_perf = (
        orders_df.groupby(["city", "state", "region", "city_tier"])
        .agg(
            orders=("order_id", "count"),
            gross_order_value=("order_value", "sum"),
            aov=("order_value", "mean"),
        )
        .reset_index()
        .sort_values("gross_order_value", ascending=False)
    )

    tier_perf = (
        orders_df.groupby("city_tier")
        .agg(
            orders=("order_id", "count"),
            customers=("customer_id", "nunique"),
            gross_order_value=("order_value", "sum"),
            aov=("order_value", "mean"),
            avg_delivery_days=("actual_delivery_days", "mean"),
            late_delivery_rate_pct=("is_late_delivery_flag", lambda s: s.dropna().mean() * 100),
        )
        .reset_index()
        .sort_values("orders", ascending=False)
    )

    # 7. Payment Method & Sale Event & Device Analysis
    payment_perf = (
        orders_df.groupby("payment_method")
        .agg(
            orders=("order_id", "count"),
            gross_order_value=("order_value", "sum"),
            aov=("order_value", "mean"),
            rto_orders=("order_status", lambda s: (s == "RTO (Returned to Origin)").sum()),
            cancelled_orders=("order_status", lambda s: (s == "Cancelled").sum()),
        )
        .reset_index()
        .sort_values("orders", ascending=False)
    )
    payment_items = (
        df.groupby("payment_method")
        .agg(items=("order_item_id", "count"), returned_items=("is_returned", "sum"))
        .reset_index()
    )
    payment_perf = payment_perf.merge(payment_items, on="payment_method")
    payment_perf["rto_rate_pct"] = (payment_perf["rto_orders"] / payment_perf["orders"] * 100).round(2)
    payment_perf["return_rate_pct"] = (payment_perf["returned_items"] / payment_perf["items"] * 100).round(2)

    sale_event_perf = (
        orders_df.groupby("sale_event_clean")
        .agg(
            orders=("order_id", "count"),
            gross_order_value=("order_value", "sum"),
            aov=("order_value", "mean"),
        )
        .reset_index()
        .sort_values("orders", ascending=False)
    )
    sale_items = (
        df.groupby("sale_event_clean")
        .agg(
            items=("order_item_id", "count"),
            avg_discount_pct=("discount_pct", "mean"),
            returned_items=("is_returned", "sum"),
        )
        .reset_index()
    )
    sale_event_perf = sale_event_perf.merge(sale_items, on="sale_event_clean")
    sale_event_perf["return_rate_pct"] = (
        sale_event_perf["returned_items"] / sale_event_perf["items"] * 100
    ).round(2)

    # 8. Return Deep Dive (Reasons, Status, Refund Mode, Discount Band impact)
    returns_only = df[df["is_returned"]].copy()
    return_reasons = (
        returns_only.groupby("return_reason")
        .agg(
            returns=("return_id", "count"),
            approved_returns=("is_approved_return", "sum"),
            refund_amount_sum=("refund_amount", "sum"),
            avg_days_to_return=("days_to_return", "mean"),
        )
        .reset_index()
        .sort_values("returns", ascending=False)
    )
    return_reasons["share_pct"] = (
        return_reasons["returns"] / len(returns_only) * 100
    ).round(2)

    return_status_breakdown = (
        returns_only.groupby("return_status")
        .agg(
            returns=("return_id", "count"),
            refund_amount_sum=("refund_amount", "sum"),
            avg_refund_days=("refund_days", "mean"),
        )
        .reset_index()
    )

    discount_vs_returns = (
        df.groupby("discount_band", observed=False)
        .agg(
            items=("order_item_id", "count"),
            gross_item_value=("item_total", "sum"),
            returned_items=("is_returned", "sum"),
        )
        .reset_index()
    )
    discount_vs_returns["return_rate_pct"] = (
        discount_vs_returns["returned_items"] / discount_vs_returns["items"] * 100
    ).round(2)

    # 9. Operations: Courier Partner & Fulfillment Channel & Cancel Reasons
    courier_perf = (
        orders_df[orders_df["actual_delivery_days"].notna()]
        .groupby("courier_partner")
        .agg(
            delivered_orders=("order_id", "count"),
            avg_promised_days=("promised_delivery_days", "mean"),
            avg_actual_days=("actual_delivery_days", "mean"),
            late_delivery_rate_pct=("is_late_delivery_flag", lambda s: s.mean() * 100),
        )
        .reset_index()
        .sort_values("delivered_orders", ascending=False)
    )

    fulfillment_perf = (
        df.groupby("fulfilled_by")
        .agg(
            items=("order_item_id", "count"),
            gross_item_value=("item_total", "sum"),
            returned_items=("is_returned", "sum"),
            avg_actual_delivery_days=("actual_delivery_days", "mean"),
            late_delivery_rate_pct=("is_late_delivery_flag", lambda s: s.dropna().mean() * 100),
        )
        .reset_index()
    )
    fulfillment_perf["return_rate_pct"] = (
        fulfillment_perf["returned_items"] / fulfillment_perf["items"] * 100
    ).round(2)

    cancel_reasons = (
        orders_df[orders_df["cancel_reason"].notna()]
        .groupby("cancel_reason")
        .agg(cancelled_orders=("order_id", "count"), lost_order_value=("order_value", "sum"))
        .reset_index()
        .sort_values("cancelled_orders", ascending=False)
    )

    # 10. Customer Membership & Device
    plus_perf = (
        orders_df.groupby("is_plus_member")
        .agg(
            orders=("order_id", "count"),
            customers=("customer_id", "nunique"),
            gross_order_value=("order_value", "sum"),
            aov=("order_value", "mean"),
        )
        .reset_index()
    )

    device_perf = (
        orders_df.groupby("device")
        .agg(
            orders=("order_id", "count"),
            gross_order_value=("order_value", "sum"),
            aov=("order_value", "mean"),
        )
        .reset_index()
        .sort_values("orders", ascending=False)
    )

    summary = {
        "kpis": kpis,
        "order_status_summary": _records(order_status_summary),
        "item_status_summary": _records(item_status_summary),
        "monthly_trends": _records(monthly_trends),
        "category_performance": _records(category_perf),
        "sub_category_performance": _records(sub_category_perf.head(20)),
        "top_products_by_revenue": _records(top_products_by_revenue),
        "top_brands": _records(top_brands),
        "region_performance": _records(region_perf),
        "state_performance": _records(state_perf),
        "city_performance_top15": _records(city_perf.head(15)),
        "city_tier_performance": _records(tier_perf),
        "payment_performance": _records(payment_perf),
        "sale_event_performance": _records(sale_event_perf),
        "return_reasons": _records(return_reasons),
        "return_status_breakdown": _records(return_status_breakdown),
        "discount_vs_returns": _records(discount_vs_returns),
        "courier_performance": _records(courier_perf),
        "fulfillment_performance": _records(fulfillment_perf),
        "cancel_reasons": _records(cancel_reasons),
        "plus_membership_performance": _records(plus_perf),
        "device_performance": _records(device_perf),
    }

    out_file = output_dir / "eda_summary.json"
    out_file.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    logger.info("Saved EDA summary to %s", out_file)
    return summary
