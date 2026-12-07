
from datetime import UTC, datetime

import pandas as pd


def check_data_freshness(
    df: pd.DataFrame,
    date_column: str = "transaction_date",
    max_age_days: int = 365,
    reference_date=None,
) -> dict:
    """Check missing, invalid, future, and stale transaction dates."""

    if date_column not in df.columns:
        raise ValueError(f"Date column not found: {date_column}")

    if reference_date is None:
        reference_date = datetime.now(UTC).date()
    elif isinstance(reference_date, str):
        reference_date = pd.Timestamp(reference_date).date()
    elif isinstance(reference_date, pd.Timestamp):
        reference_date = reference_date.date()

    dates = pd.to_datetime(
        df[date_column],
        format="%m/%d/%Y",
        errors="coerce",
    )

    missing_or_invalid = dates.isna()
    #future_dates = dates.notna() & (dates.dt.date > reference_date)
    future_dates = dates.notna() & (
    dates > pd.Timestamp(reference_date)
)

    oldest_allowed_date = (
        pd.Timestamp(reference_date)
        - pd.Timedelta(days=max_age_days)
    )

    stale_dates = (
        dates.notna()
        & (dates < oldest_allowed_date)
        & ~future_dates
    )

    missing_count = int(missing_or_invalid.sum())
    future_count = int(future_dates.sum())
    stale_count = int(stale_dates.sum())

    total_issues = missing_count + future_count + stale_count

    return {
        "rule_name": "data_freshness",
        "status": "FAILED" if total_issues > 0 else "PASSED",
        "total_records": len(df),
        "missing_or_invalid_dates": missing_count,
        "future_dates": future_count,
        "stale_dates": stale_count,
        "max_age_days": max_age_days,
        "reference_date": str(reference_date),
    }


if __name__ == "__main__":
    from src.common.constants import (
        INITIAL_DATA_DIR,
        INITIAL_DATASET_NAME,
    )
    from src.ingestion.file_loader import load_csv_file

    dataset = INITIAL_DATA_DIR / INITIAL_DATASET_NAME
    transactions = load_csv_file(dataset)

    report = check_data_freshness(transactions)

    print("\nDATA FRESHNESS VALIDATION")
    print("-" * 45)
    print("Status:", report["status"])
    print("Total records:", report["total_records"])
    print("Missing/invalid dates:", report["missing_or_invalid_dates"])
    print("Future dates:", report["future_dates"])
    print("Stale dates:", report["stale_dates"])
    print("Reference date:", report["reference_date"])
