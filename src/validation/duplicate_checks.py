
import pandas as pd


def check_duplicate_transactions(
    df: pd.DataFrame,
    unique_key: str = "transaction_id",
) -> tuple[pd.Series, dict]:
    """Identify duplicate transactions using the configured unique key."""

    if unique_key not in df.columns:
        raise ValueError(
            f"Unique key column not found: {unique_key}"
        )

    # Mark every occurrence of a repeated ID, including its first occurrence.
    duplicate_mask = df[unique_key].duplicated(keep=False)


    duplicate_ids = (
        df.loc[duplicate_mask, unique_key]
        .dropna()
        .drop_duplicates()
        .tolist()
    )

    duplicate_record_count = int(duplicate_mask.sum())

    report = {
        "rule_name": "duplicate_transactions",
        "status": (
            "FAILED" if duplicate_record_count > 0 else "PASSED"
        ),
        "total_records": len(df),
        "duplicate_record_count": duplicate_record_count,
        "unique_duplicate_ids": len(duplicate_ids),
        "duplicate_ids_sample": duplicate_ids[:10],
    }

    return duplicate_mask, report


if __name__ == "__main__":
    from src.common.constants import (
        INITIAL_DATA_DIR,
        INITIAL_DATASET_NAME,
    )
    from src.ingestion.file_loader import load_csv_file

    dataset = INITIAL_DATA_DIR / INITIAL_DATASET_NAME
    transactions = load_csv_file(dataset)

    duplicate_mask, report = check_duplicate_transactions(
        transactions
    )

    print("\nDUPLICATE TRANSACTION VALIDATION")
    print("-" * 45)
    print("Status:", report["status"])
    print("Total records:", report["total_records"])
    print(
        "Duplicate records:",
        report["duplicate_record_count"],
    )
    print(
        "Unique duplicate IDs:",
        report["unique_duplicate_ids"],
    )
    print(
        "Sample duplicate IDs:",
        report["duplicate_ids_sample"],
    )
