
import pandas as pd

from src.common.constants import EXPECTED_COLUMNS


def validate_schema(
    df: pd.DataFrame,
    expected_columns: list[str] | None = None,
) -> dict:
    """Validate the structure of an incoming transaction dataset."""

    expected = expected_columns or EXPECTED_COLUMNS
    actual = list(df.columns)

    missing_columns = [
        column for column in expected
        if column not in actual
    ]

    additional_columns = [
        column for column in actual
        if column not in expected
    ]

    column_order_matches = actual == expected

    schema_valid = (
        not missing_columns
        and not additional_columns
    )

    return {
        "rule_name": "schema_validation",
        "status": "PASSED" if schema_valid else "FAILED",
        "total_columns": len(actual),
        "expected_columns": expected,
        "actual_columns": actual,
        "missing_columns": missing_columns,
        "additional_columns": additional_columns,
        "column_order_matches": column_order_matches,
    }


if __name__ == "__main__":
    from src.common.constants import (
        INITIAL_DATA_DIR,
        INITIAL_DATASET_NAME,
    )
    from src.ingestion.file_loader import load_csv_file

    dataset = INITIAL_DATA_DIR / INITIAL_DATASET_NAME
    transactions = load_csv_file(dataset)

    report = validate_schema(transactions)

    print("\nSCHEMA VALIDATION")
    print("-" * 40)
    print("Status:", report["status"])
    print("Actual columns:", report["total_columns"])
    print("Missing columns:", report["missing_columns"])
    print("Additional columns:", report["additional_columns"])
    print("Column order matches:", report["column_order_matches"])
