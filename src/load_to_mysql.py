"""Load normalized CSV tables into MySQL (`india_commerce_intelligence`).

Uses environment variables from .env (never hardcodes passwords).
"""

import csv
from pathlib import Path
from typing import List
import mysql.connector
from mysql.connector import Error

from src.config import (
    MYSQL_HOST,
    MYSQL_PORT,
    MYSQL_USER,
    MYSQL_PASSWORD,
    MYSQL_DATABASE,
    PROCESSED_DATA_DIR,
    PROJECT_ROOT,
)
from src.logger import get_logger

logger = get_logger(__name__)

TABLE_LOAD_ORDER = [
    "geography",
    "customers",
    "sellers",
    "products",
    "orders",
    "order_items",
    "returns",
]


def _read_csv_batches(csv_path: Path, batch_size: int = 2000):
    """Yield column names and batches of rows with empty strings converted to None."""
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        columns = next(reader)
        batch = []
        for row in reader:
            cleaned = [None if val == "" else val for val in row]
            batch.append(tuple(cleaned))
            if len(batch) >= batch_size:
                yield columns, batch
                batch = []
        if batch:
            yield columns, batch


def execute_sql_file(cursor, sql_path: Path) -> None:
    """Execute multi-statement SQL file cleanly."""
    sql_text = sql_path.read_text(encoding="utf-8")
    for statement in sql_text.split(";"):
        stmt = statement.strip()
        if stmt:
            cursor.execute(stmt)


def load_mysql_database() -> None:
    """Create schema, load all 7 normalized tables in FK order, and create views."""
    if not MYSQL_USER or not MYSQL_PASSWORD:
        raise EnvironmentError(
            "MYSQL_USER and MYSQL_PASSWORD must be set in your environment or .env file. "
            "Copy .env.example to .env and configure your local MySQL credentials."
        )

    tables_dir = PROCESSED_DATA_DIR / "mysql_tables"
    if not tables_dir.exists():
        raise FileNotFoundError(
            f"Normalized tables directory not found at {tables_dir}. Run `python run_pipeline.py` first."
        )

    schema_sql = PROJECT_ROOT / "sql" / "01_schema.sql"
    views_sql = PROJECT_ROOT / "sql" / "02_views.sql"

    conn = None
    try:
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
        )
        cursor = conn.cursor()

        logger.info("Executing schema creation script: %s", schema_sql)
        execute_sql_file(cursor, schema_sql)
        conn.commit()

        cursor.execute(f"USE `{MYSQL_DATABASE}`")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

        for table_name in TABLE_LOAD_ORDER:
            csv_path = tables_dir / f"{table_name}.csv"
            if not csv_path.exists():
                raise FileNotFoundError(f"Missing table CSV: {csv_path}")

            total_inserted = 0
            for columns, batch in _read_csv_batches(csv_path, batch_size=2000):
                col_list = ", ".join(f"`{c}`" for c in columns)
                placeholders = ", ".join(["%s"] * len(columns))
                insert_sql = f"INSERT INTO `{table_name}` ({col_list}) VALUES ({placeholders})"
                cursor.executemany(insert_sql, batch)
                total_inserted += len(batch)

            conn.commit()
            logger.info("Loaded %d rows into MySQL table `%s`.", total_inserted, table_name)

        logger.info("Creating analytical views from: %s", views_sql)
        execute_sql_file(cursor, views_sql)
        conn.commit()
        logger.info("MySQL database `%s` setup and loading completed!", MYSQL_DATABASE)

    except Error as exc:
        logger.error("MySQL error encountered: %s", exc)
        raise
    finally:
        if conn is not None and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    load_mysql_database()
