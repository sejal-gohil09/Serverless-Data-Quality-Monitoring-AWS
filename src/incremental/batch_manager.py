
from pathlib import Path

import pandas as pd

from src.common.constants import INCREMENTAL_DATA_DIR
from src.common.utils import load_yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PIPELINE_CONFIG = PROJECT_ROOT / "config" / "pipeline_config.yaml"


def get_batch_configuration() -> dict:
    """Read expected batch names and record counts from YAML."""
    config = load_yaml(PIPELINE_CONFIG)

    batch_config = config["batch_processing"]

    return batch_config["batches"]


def discover_batches() -> list[dict]:
    """Discover incremental batch CSV files."""

    expected_batches = get_batch_configuration()
    discovered = []

    for batch_name, expected_rows in expected_batches.items():
        batch_directory = INCREMENTAL_DATA_DIR / batch_name
        filename = f"transactions_{batch_name}.csv"
        file_path = batch_directory / filename

        discovered.append({
            "batch_name": batch_name,
            "file_path": file_path,
            "expected_rows": expected_rows,
            "exists": file_path.is_file(),
        })

    return discovered


def validate_batch(batch: dict) -> dict:
    """Validate batch existence, schema and record count."""

    file_path = batch["file_path"]

    result = {
        "batch_name": batch["batch_name"],
        "exists": file_path.is_file(),
        "expected_rows": batch["expected_rows"],
        "actual_rows": 0,
        "schema_valid": False,
        "row_count_valid": False,
        "status": "FAILED",
    }

    if not result["exists"]:
        result["error"] = f"Batch file not found: {file_path}"
        return result

    try:
        df = pd.read_csv(file_path)

        expected_columns = [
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

        result["actual_rows"] = len(df)
        result["schema_valid"] = list(df.columns) == expected_columns
        result["row_count_valid"] = (
            len(df) == batch["expected_rows"]
        )

        if result["schema_valid"] and result["row_count_valid"]:
            result["status"] = "PASSED"

    
    except (OSError, pd.errors.ParserError, UnicodeDecodeError) as exc:
        result["error"] = str(exc)

    return result


def validate_all_batches() -> dict:
    """Validate every configured incremental batch."""

    batches = discover_batches()
    results = [validate_batch(batch) for batch in batches]

    return {
        "total_batches": len(results),
        "passed_batches": sum(
            item["status"] == "PASSED" for item in results
        ),
        "failed_batches": sum(
            item["status"] == "FAILED" for item in results
        ),
        "total_expected_records": sum(
            item["expected_rows"] for item in batches
        ),
        "total_actual_records": sum(
            item["actual_rows"] for item in results
        ),
        "results": results,
    }


if __name__ == "__main__":
    report = validate_all_batches()

    print("\nINCREMENTAL BATCH VALIDATION")
    print("-" * 45)

    for item in report["results"]:
        print(
            f"{item['batch_name']}: {item['status']} | "
            f"{item['actual_rows']:,}/{item['expected_rows']:,} rows"
        )

    print("-" * 45)
    print("Total batches:", report["total_batches"])
    print("Passed:", report["passed_batches"])
    print("Failed:", report["failed_batches"])
    print("Expected records:", report["total_expected_records"])
    print("Actual records:", report["total_actual_records"])
