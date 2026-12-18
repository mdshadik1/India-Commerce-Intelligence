"""Central configuration and path management for India Commerce Intelligence 360."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env if present
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# Directory paths
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
TABLEAU_EXPORTS_DIR = DATA_DIR / "tableau_exports"

REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
LOGS_DIR = PROJECT_ROOT / "logs"

# Dataset settings
KAGGLE_DATASET_ID = "abirambharathisa/india-e-commerce-orders-and-returns-2024-2026"
TARGET_WORKING_ROWS = int(os.getenv("TARGET_WORKING_ROWS", "100000"))
RANDOM_SEED = int(os.getenv("RANDOM_SEED", "42"))

# MySQL settings (never hardcode credentials)
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "india_commerce_intelligence")
