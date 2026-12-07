
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Project configuration files
CONFIG_DIR = PROJECT_ROOT / "config"
PIPELINE_CONFIG_FILE = CONFIG_DIR / "pipeline_config.yaml"
QUALITY_RULES_FILE = CONFIG_DIR / "quality_rules.yaml"
LOGGING_CONFIG_FILE = CONFIG_DIR / "logging_config.yaml"

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
INITIAL_DATA_DIR = RAW_DATA_DIR / "initial"
INCREMENTAL_DATA_DIR = RAW_DATA_DIR / "incremental"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
REJECTED_DATA_DIR = DATA_DIR / "rejected"
SAMPLES_DATA_DIR = DATA_DIR / "samples"

# Reporting directories
REPORTS_DIR = PROJECT_ROOT / "reports"
QUALITY_REPORTS_DIR = REPORTS_DIR / "data_quality"
EXECUTION_LOGS_DIR = REPORTS_DIR / "execution_logs"

# Database
DATABASE_PATH = PROCESSED_DATA_DIR / "quality_monitoring.duckdb"

# Source dataset
INITIAL_DATASET_NAME = "Financial_Transactions_Dirty.csv"

# Expected transaction schema
EXPECTED_COLUMNS = [
    "transaction_id",
    "transaction_date",
    "customer_id",
    "account_type",
    "transaction_type",
    "amount",
    "currency",
    "merchant",
    "transaction_status",
]

# Incremental processing
EXPECTED_BATCH_COUNT = 6
EXPECTED_INCREMENTAL_RECORDS = 952_000

# Project execution defaults
DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_ENCODING = "utf-8"
DEFAULT_CSV_DELIMITER = ","

# AWS deployment is disabled by default
AWS_DEPLOYMENT_ENABLED = False
DEFAULT_AWS_REGION = "eu-west-2"
