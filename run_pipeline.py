"""End-to-end Python pipeline runner for India Commerce Intelligence 360."""

import json
from src.config import PROCESSED_DATA_DIR, REPORTS_DIR
from src.logger import get_logger
from src.data_loading.load_data import load_raw_dataset, select_reproducible_working_sample
from src.cleaning.clean_data import (
    clean_and_engineer_features,
    split_normalized_tables,
    save_processed_outputs,
)
from src.analysis.eda import run_eda
from src.visualization.charts import generate_all_charts
from src.tableau_export import export_tableau_datasets

logger = get_logger(__name__)


def main() -> None:
    """Execute data loading, working sample selection, cleaning, EDA, charts, and Tableau exports."""
    logger.info("=== Starting India Commerce Intelligence 360 Pipeline ===")

    # 1. Load preserved raw dataset (chunked read for memory safety)
    raw_df = load_raw_dataset(chunksize=50000)

    # 2. Select reproducible ~100,000-record order-intact working dataset
    working_raw_df = select_reproducible_working_sample(raw_df)
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    working_raw_df.to_csv(PROCESSED_DATA_DIR / "working_sample_raw_subset.csv", index=False)

    # 3. Clean data, run consistency checks, engineer features
    clean_df, quality_log = clean_and_engineer_features(working_raw_df)

    # Save data quality JSON
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    quality_path = REPORTS_DIR / "data_quality_summary.json"
    quality_path.write_text(json.dumps(quality_log, indent=2), encoding="utf-8")
    logger.info("Saved data quality summary to %s", quality_path)

    # 4. Split into normalized 3NF tables and persist processed outputs
    tables = split_normalized_tables(clean_df)
    save_processed_outputs(clean_df, tables)

    # 5. Run Exploratory Data Analysis
    eda_summary = run_eda(clean_df)
    logger.info("Headline KPIs computed: %s", json.dumps(eda_summary["kpis"], indent=2))

    # 6. Generate Matplotlib/Seaborn charts
    chart_paths = generate_all_charts(clean_df)
    logger.info("Charts created: %s", [str(p.name) for p in chart_paths])

    # 7. Export Tableau-ready CSV datasets
    tableau_paths = export_tableau_datasets(clean_df)
    logger.info("Tableau CSVs created: %s", [str(p.name) for p in tableau_paths.values()])

    logger.info("=== Pipeline Finished Successfully ===")


if __name__ == "__main__":
    main()
