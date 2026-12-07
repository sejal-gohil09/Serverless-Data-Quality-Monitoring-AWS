
import pandas as pd

from src.common.constants import EXPECTED_COLUMNS


def check_null_values(
    df: pd.DataFrame,
    required_columns: list[str] | None = None,
) -> dict:
    """Identify missing values in required transaction fields."""

    columns = required_columns or EXPECTED_COLUMNS

    missing_columns = [
        column for column in columns if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Required columns are missing: {missing_columns}"
        )

    null_counts = df[columns].isna().sum()

    # Treat whitespace-only strings as missing values too.
    for column in columns:
        if (
            pd.api.types.is_object_dtype(df[column])
            or pd.api.types.is_string_dtype(df[column])
        ):
            blank_count = df[column].astype("string").str.strip().eq("").sum()
            null_counts[column] += int(blank_count)

    total_missing = int(null_counts.sum())

    return {
        "rule_name": "required_fields",
        "status": "PASSED" if total_missing == 0 else "FAILED",
        "total_records": len(df),
        "total_missing_values": total_missing,
        "columns_with_missing_values": {
            column: int(count)
            for column, count in null_counts.items()
            if count > 0
        },
    }


if __name__ == "__main__":
    from src.common.constants import (
        INITIAL_DATA_DIR,
        INITIAL_DATASET_NAME,
    )
    from src.ingestion.file_loader import load_csv_file

    dataset = INITIAL_DATA_DIR / INITIAL_DATASET_NAME
    transactions = load_csv_file(dataset)

    report = check_null_values(transactions)

    print("\nNULL VALUE VALIDATION")
    print("-" * 40)
    print("Status:", report["status"])
    print("Total records:", report["total_records"])
    print("Total missing values:", report["total_missing_values"])
    print("Columns with missing values:")

    for column, count in report["columns_with_missing_values"].items():
        print(f"  {column}: {count:,}")
