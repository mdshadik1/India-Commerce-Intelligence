"""Data loading and reproducible working-sample selection utilities."""

from pathlib import Path
from typing import Optional
import numpy as np
import pandas as pd

from src.config import RAW_DATA_DIR, TARGET_WORKING_ROWS, RANDOM_SEED
from src.logger import get_logger

logger = get_logger(__name__)

RAW_FILENAME = "india_ecommerce_orders_returns.csv"


def load_raw_dataset(
    file_path: Optional[Path] = None,
    chunksize: Optional[int] = None,
) -> pd.DataFrame:
    """Load the preserved raw CSV (or Excel) dataset without modifying it.

    Supports optional chunked reading for memory-efficient processing of large CSVs.
    """
    target_path = file_path or (RAW_DATA_DIR / RAW_FILENAME)
    if not target_path.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at {target_path}. "
            "Run `python -m src.data_loading.download_dataset` first."
        )

    suffix = target_path.suffix.lower()
    if suffix == ".csv":
        if chunksize:
            logger.info("Reading %s in chunks of %d rows...", target_path.name, chunksize)
            chunks = pd.read_csv(target_path, chunksize=chunksize, low_memory=False)
            df = pd.concat(chunks, ignore_index=True)
        else:
            logger.info("Reading raw CSV file: %s", target_path.name)
            df = pd.read_csv(target_path, low_memory=False)
    elif suffix in {".xlsx", ".xls"}:
        logger.info("Reading raw Excel file: %s", target_path.name)
        df = pd.read_excel(target_path)
    else:
        raise ValueError(f"Unsupported file format: {suffix}")

    logger.info("Loaded raw dataset with shape: %s", df.shape)
    return df


def select_reproducible_working_sample(
    df: pd.DataFrame,
    target_rows: int = TARGET_WORKING_ROWS,
    random_seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Select an order-intact working sample of approximately `target_rows` item rows.

    Why sample by `order_id` instead of random rows?
    Because an order can have 1 to 5 items (`order_item_id`). Sampling individual rows
    would split multi-item orders and break order-level totals (`order_value`,
    `items_count`, `amount_paid`). Sampling whole `order_id`s preserves 100%
    relational and financial integrity while achieving ~target_rows item records.
    """
    if len(df) <= target_rows:
        logger.info(
            "Dataset has %d rows (<= target %d); returning full dataset.",
            len(df),
            target_rows,
        )
        return df.copy()

    order_counts = (
        df.groupby("order_id", sort=True)["order_item_id"]
        .count()
        .reset_index(name="n_items")
    )

    rng = np.random.default_rng(random_seed)
    shuffled_indices = rng.permutation(len(order_counts))
    shuffled_orders = order_counts.iloc[shuffled_indices].reset_index(drop=True)
    shuffled_orders["cum_items"] = shuffled_orders["n_items"].cumsum()

    # Pick the cutoff whose cumulative item count is closest to target_rows
    diffs = (shuffled_orders["cum_items"] - target_rows).abs()
    cutoff_idx = int(diffs.idxmin())
    selected_order_ids = set(shuffled_orders.loc[:cutoff_idx, "order_id"])

    working_df = (
        df[df["order_id"].isin(selected_order_ids)]
        .sort_values(["order_datetime", "order_id", "order_item_id"])
        .reset_index(drop=True)
    )

    logger.info(
        "Selected %d complete orders (%d item rows) out of %d orders (%d rows) using seed=%d.",
        working_df["order_id"].nunique(),
        len(working_df),
        df["order_id"].nunique(),
        len(df),
        random_seed,
    )
    return working_df
