
import random
from pathlib import Path

import pandas as pd

RANDOM_SEED = 20261202

ACCOUNT_TYPES = ["Savings", "Checking", "Current"]
TRANSACTION_STATUSES = ["Completed", "Pending", "Failed"]


def inject_quality_issues(
    input_file: str | Path,
    output_file: str | Path,
    seed: int = RANDOM_SEED,
) -> dict:
    """Create a dirty dataset with controlled data-quality issues."""

    input_path = Path(input_file)
    output_path = Path(output_file)

    if not input_path.is_file():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    random.seed(seed)

    df = pd.read_csv(input_path)

    required_columns = {
        "transaction_id",
        "transaction_date",
        "customer_id",
        "account_type",
        "transaction_type",
        "amount",
        "currency",
        "merchant",
        "transaction_status",
    }

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Input file is missing columns: {sorted(missing_columns)}"
        )

    df = df.copy()
    total_rows = len(df)

    if total_rows == 0:
        raise ValueError("Input dataset contains no records.")

    # Determine controlled issue counts.
    missing_count = max(1, int(total_rows * 0.02))
    duplicate_count = max(1, int(total_rows * 0.01))
    invalid_count = max(1, int(total_rows * 0.005))

    indexes = list(df.index)
    random.shuffle(indexes)

    missing_customer_indexes = indexes[:missing_count]
    missing_merchant_indexes = indexes[
        missing_count:missing_count + invalid_count
    ]
    negative_amount_indexes = indexes[
        missing_count + invalid_count:
        missing_count + (2 * invalid_count)
    ]
    future_date_indexes = indexes[
        missing_count + (2 * invalid_count):
        missing_count + (3 * invalid_count)
    ]
    invalid_account_indexes = indexes[
        missing_count + (3 * invalid_count):
        missing_count + (4 * invalid_count)
    ]
    invalid_status_indexes = indexes[
        missing_count + (4 * invalid_count):
        missing_count + (5 * invalid_count)
    ]

    # Inject missing values.
    df.loc[missing_customer_indexes, "customer_id"] = None
    df.loc[missing_merchant_indexes, "merchant"] = None

    # Inject negative amounts.
    df.loc[negative_amount_indexes, "amount"] = -abs(
        pd.to_numeric(
            df.loc[negative_amount_indexes, "amount"],
            errors="coerce",
        )
    )

    # Inject future dates.
    df.loc[future_date_indexes, "transaction_date"] = "01/01/2099"

    # Inject invalid account types.
    df.loc[invalid_account_indexes, "account_type"] = "Unknown"

    # Inject invalid transaction statuses.
    df.loc[invalid_status_indexes, "transaction_status"] = "Unknown"

    # Inject duplicate transaction IDs by copying existing records.
    duplicate_indexes = random.choices(
        indexes,
        k=duplicate_count,
    )

    duplicate_records = df.loc[duplicate_indexes].copy()

    df = pd.concat(
        [df, duplicate_records],
        ignore_index=True,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    results = {
        "original_rows": total_rows,
        "output_rows": len(df),
        "missing_customer_ids": len(missing_customer_indexes),
        "missing_merchants": len(missing_merchant_indexes),
        "negative_amounts": len(negative_amount_indexes),
        "future_dates": len(future_date_indexes),
        "invalid_account_types": len(invalid_account_indexes),
        "invalid_statuses": len(invalid_status_indexes),
        "duplicate_records_added": duplicate_count,
        "output_file": str(output_path),
    }

    return results


if __name__ == "__main__":
    from src.common.constants import INITIAL_DATA_DIR, INITIAL_DATASET_NAME

    source = INITIAL_DATA_DIR / INITIAL_DATASET_NAME
    destination = (
        INITIAL_DATA_DIR / "financial_transactions_with_issues.csv"
    )

    summary = inject_quality_issues(source, destination)

    print("\nQUALITY ISSUE INJECTION SUMMARY")
    print("-" * 40)

    for key, value in summary.items():
        print(f"{key}: {value}")
