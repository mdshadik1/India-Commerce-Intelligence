"""Visualization module generating clean Matplotlib/Seaborn charts."""

from pathlib import Path
from typing import List
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import pandas as pd

from src.config import FIGURES_DIR
from src.logger import get_logger

logger = get_logger(__name__)

# Consistent executive color palette
PRIMARY_NAVY = "#1B365D"
ACCENT_TEAL = "#008080"
CORAL_ALERT = "#D9534F"
AMBER_WARN = "#E69F00"
SLATE_GRAY = "#5C6B73"


def _configure_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 200,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def generate_all_charts(df: pd.DataFrame, output_dir: Path = FIGURES_DIR) -> List[Path]:
    """Create all 6 analytical charts and save them as PNG files in reports/figures/."""
    output_dir.mkdir(parents=True, exist_ok=True)
    _configure_style()
    orders_df = df.drop_duplicates(subset=["order_id"]).copy()
    saved_paths: List[Path] = []

    # 1. Monthly Gross Order Value & Order Volume Trend
    monthly = (
        orders_df.groupby("order_year_month")
        .agg(orders=("order_id", "count"), revenue=("order_value", "sum"))
        .reset_index()
        .sort_values("order_year_month")
    )
    fig, ax1 = plt.subplots(figsize=(13, 5.5))
    ax1.plot(
        monthly["order_year_month"],
        monthly["revenue"] / 1e7,
        color=PRIMARY_NAVY,
        marker="o",
        linewidth=2.3,
        label="Gross Order Value (INR Crores)",
    )
    ax1.set_ylabel("Gross Order Value (INR Crores)", color=PRIMARY_NAVY, fontweight="bold")
    ax1.tick_params(axis="x", rotation=45)
    ax2 = ax1.twinx()
    ax2.bar(
        monthly["order_year_month"],
        monthly["orders"],
        alpha=0.25,
        color=ACCENT_TEAL,
        label="Order Count",
    )
    ax2.set_ylabel("Monthly Orders", color=ACCENT_TEAL, fontweight="bold")
    ax2.spines["top"].set_visible(False)
    ax1.set_title("Monthly Sales & Order Volume Trend (Jan 2024 – Sep 2026)")
    fig.tight_layout()
    p1 = output_dir / "01_monthly_revenue_orders_trend.png"
    fig.savefig(p1)
    plt.close(fig)
    saved_paths.append(p1)

    # 2. Category Revenue vs Return Rate
    cat = (
        df.groupby("category")
        .agg(
            revenue=("item_total", "sum"),
            items=("order_item_id", "count"),
            returned=("is_returned", "sum"),
        )
        .reset_index()
    )
    cat["return_rate"] = cat["returned"] / cat["items"] * 100
    cat_rev = cat.sort_values("revenue", ascending=True)
    cat_ret = cat.sort_values("return_rate", ascending=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
    ax1.barh(cat_rev["category"], cat_rev["revenue"] / 1e7, color=PRIMARY_NAVY)
    ax1.set_title("Gross Item Revenue by Category (INR Crores)")
    ax1.set_xlabel("Revenue (INR Crores)")
    for idx, val in enumerate(cat_rev["revenue"] / 1e7):
        ax1.text(val + 0.15, idx, f"INR {val:.2f} Cr", va="center", fontsize=8.5)
    ax1.set_xlim(0, (cat_rev["revenue"].max() / 1e7) * 1.22)

    colors_ret = [CORAL_ALERT if r >= 20 else ACCENT_TEAL for r in cat_ret["return_rate"]]
    ax2.barh(cat_ret["category"], cat_ret["return_rate"], color=colors_ret)
    ax2.set_title("Item Return Rate (%) by Category")
    ax2.set_xlabel("Return Rate (%)")
    ax2.xaxis.set_major_formatter(mtick.PercentFormatter())
    for idx, val in enumerate(cat_ret["return_rate"]):
        ax2.text(val + 0.3, idx, f"{val:.1f}%", va="center", fontsize=8.5)
    ax2.set_xlim(0, cat_ret["return_rate"].max() * 1.18)

    fig.tight_layout()
    p2 = output_dir / "02_category_revenue_and_return_rate.png"
    fig.savefig(p2)
    plt.close(fig)
    saved_paths.append(p2)

    # 3. Top 10 States & Regional Performance
    state_rev = (
        orders_df.groupby("state")
        .agg(revenue=("order_value", "sum"), orders=("order_id", "count"))
        .reset_index()
        .sort_values("revenue", ascending=False)
        .head(10)
        .sort_values("revenue", ascending=True)
    )
    region_rev = (
        orders_df.groupby("region")
        .agg(revenue=("order_value", "sum"), orders=("order_id", "count"))
        .reset_index()
        .sort_values("revenue", ascending=True)
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
    ax1.barh(state_rev["state"], state_rev["revenue"] / 1e7, color=ACCENT_TEAL)
    ax1.set_title("Top 10 States by Gross Order Value (INR Crores)")
    ax1.set_xlabel("Gross Order Value (INR Crores)")
    for idx, val in enumerate(state_rev["revenue"] / 1e7):
        ax1.text(val + 0.1, idx, f"INR {val:.2f} Cr", va="center", fontsize=8.5)
    ax1.set_xlim(0, (state_rev["revenue"].max() / 1e7) * 1.22)

    ax2.barh(region_rev["region"], region_rev["orders"], color=PRIMARY_NAVY)
    ax2.set_title("Total Orders by Indian Region")
    ax2.set_xlabel("Orders")
    for idx, val in enumerate(region_rev["orders"]):
        ax2.text(val + 150, idx, f"{val:,}", va="center", fontsize=8.5)
    ax2.set_xlim(0, region_rev["orders"].max() * 1.18)

    fig.tight_layout()
    p3 = output_dir / "03_top_states_and_region_performance.png"
    fig.savefig(p3)
    plt.close(fig)
    saved_paths.append(p3)

    # 4. Order Status Breakdown & Payment Method Performance
    status_cnt = orders_df["order_status"].value_counts().sort_values(ascending=True)
    pay_df = (
        orders_df.groupby("payment_method")
        .agg(
            orders=("order_id", "count"),
            rto_rate=("order_status", lambda s: (s == "RTO (Returned to Origin)").mean() * 100),
        )
        .reset_index()
        .sort_values("orders", ascending=True)
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.2))
    ax1.barh(status_cnt.index, status_cnt.values, color=PRIMARY_NAVY)
    ax1.set_title("Order Volume by Final Order Status")
    ax1.set_xlabel("Number of Orders")
    for idx, val in enumerate(status_cnt.values):
        ax1.text(val + 300, idx, f"{val:,}", va="center", fontsize=8.5)

    ax2.barh(pay_df["payment_method"], pay_df["rto_rate"], color=AMBER_WARN)
    ax2.set_title("RTO (Return-to-Origin) Rate (%) by Payment Method")
    ax2.set_xlabel("RTO Rate (%)")
    ax2.xaxis.set_major_formatter(mtick.PercentFormatter())
    for idx, val in enumerate(pay_df["rto_rate"]):
        ax2.text(val + 0.05, idx, f"{val:.2f}%", va="center", fontsize=8.5)

    fig.tight_layout()
    p4 = output_dir / "04_order_status_and_payment_method.png"
    fig.savefig(p4)
    plt.close(fig)
    saved_paths.append(p4)

    # 5. Return Reasons & Discount Band Impact on Returns
    reasons = (
        df[df["is_returned"]]["return_reason"]
        .value_counts()
        .sort_values(ascending=True)
    )
    disc_ret = (
        df.groupby("discount_band", observed=False)
        .agg(items=("order_item_id", "count"), returned=("is_returned", "sum"))
        .reset_index()
    )
    disc_ret["return_rate"] = disc_ret["returned"] / disc_ret["items"] * 100
    band_order = ["0% (No Discount)", "1-20%", "21-40%", "41-60%", "60%+"]
    disc_ret["discount_band"] = pd.Categorical(
        disc_ret["discount_band"], categories=band_order, ordered=True
    )
    disc_ret = disc_ret.sort_values("discount_band")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.2))
    ax1.barh(reasons.index, reasons.values, color=CORAL_ALERT)
    ax1.set_title("Top Customer Return Reasons (Item Count)")
    ax1.set_xlabel("Returned Items")
    for idx, val in enumerate(reasons.values):
        ax1.text(val + 30, idx, f"{val:,}", va="center", fontsize=8.5)

    ax2.bar(disc_ret["discount_band"].astype(str), disc_ret["return_rate"], color=PRIMARY_NAVY)
    ax2.set_title("Return Rate (%) Across Discount Tiers")
    ax2.set_xlabel("Discount Band")
    ax2.set_ylabel("Return Rate (%)")
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter())
    for idx, val in enumerate(disc_ret["return_rate"]):
        ax2.text(idx, val + 0.3, f"{val:.1f}%", ha="center", fontsize=8.5)

    fig.tight_layout()
    p5 = output_dir / "05_return_reasons_and_discount_impact.png"
    fig.savefig(p5)
    plt.close(fig)
    saved_paths.append(p5)

    # 6. Courier Late Delivery Rate & Fulfillment Channel Return Rate
    courier = (
        orders_df[orders_df["actual_delivery_days"].notna()]
        .groupby("courier_partner")
        .agg(late_rate=("is_late_delivery_flag", lambda s: s.mean() * 100))
        .reset_index()
        .sort_values("late_rate", ascending=True)
    )
    fulfill = (
        df.groupby("fulfilled_by")
        .agg(
            return_rate=("is_returned", lambda s: s.mean() * 100),
            late_rate=("is_late_delivery_flag", lambda s: s.dropna().mean() * 100),
        )
        .reset_index()
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5))
    ax1.barh(courier["courier_partner"], courier["late_rate"], color=SLATE_GRAY)
    ax1.set_title("Late Delivery Rate (%) by Courier Partner")
    ax1.set_xlabel("Late Delivery Rate (%)")
    ax1.xaxis.set_major_formatter(mtick.PercentFormatter())
    for idx, val in enumerate(courier["late_rate"]):
        ax1.text(val + 0.2, idx, f"{val:.1f}%", va="center", fontsize=8.5)

    x_pos = range(len(fulfill))
    width = 0.35
    ax2.bar(
        [x - width / 2 for x in x_pos],
        fulfill["return_rate"],
        width=width,
        label="Return Rate (%)",
        color=CORAL_ALERT,
    )
    ax2.bar(
        [x + width / 2 for x in x_pos],
        fulfill["late_rate"],
        width=width,
        label="Late Delivery Rate (%)",
        color=PRIMARY_NAVY,
    )
    ax2.set_xticks(list(x_pos))
    ax2.set_xticklabels(fulfill["fulfilled_by"])
    ax2.set_title("Fulfillment Channel: Return Rate vs Late Delivery Rate")
    ax2.set_ylabel("Percentage (%)")
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax2.legend()

    fig.tight_layout()
    p6 = output_dir / "06_delivery_sla_and_fulfillment.png"
    fig.savefig(p6)
    plt.close(fig)
    saved_paths.append(p6)

    logger.info("Generated %d charts in %s", len(saved_paths), output_dir)
    return saved_paths
