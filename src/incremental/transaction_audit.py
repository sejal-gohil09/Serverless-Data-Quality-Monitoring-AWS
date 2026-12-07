
import json

import pandas as pd

from src.common.constants import PROJECT_ROOT
from src.common.utils import ensure_directory, get_utc_timestamp

AUDIT_DIRECTORY = PROJECT_ROOT / "reports" / "execution_logs"
AUDIT_FILE = AUDIT_DIRECTORY / "processed_transaction_ids.json"


def load_processed_transaction_ids() -> set[str]:
    """Load transaction IDs from previously successful batches."""

    if not AUDIT_FILE.exists():
        return set()

    with AUDIT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise TypeError("Invalid transaction audit file.")

    transaction_ids = data.get("transaction_ids", [])

    if not isinstance(transaction_ids, list):
        raise TypeError("Invalid transaction ID list.")

    return {str(transaction_id) for transaction_id in transaction_ids}


def find_cross_batch_duplicates(
    df: pd.DataFrame,
    unique_key: str = "transaction_id",
) -> tuple[pd.Series, dict]:
    """Identify IDs already recorded from previously processed batches."""

    if unique_key not in df.columns:
        raise ValueError(f"Unique key column not found: {unique_key}")

    processed_ids = load_processed_transaction_ids()

    duplicate_mask = (
        df[unique_key].notna()
        & df[unique_key].astype("string").isin(processed_ids)
    )

    duplicate_ids = (
        df.loc[duplicate_mask, unique_key]
        .astype(str)
        .drop_duplicates()
        .tolist()
    )

    report = {
        "rule_name": "cross_batch_duplicates",
        "status": "FAILED" if duplicate_mask.any() else "PASSED",
        "total_records": len(df),
        "duplicate_record_count": int(duplicate_mask.sum()),
        "unique_duplicate_ids": len(duplicate_ids),
        "duplicate_ids_sample": duplicate_ids[:10],
    }

    return duplicate_mask, report


def record_transaction_ids(
    df: pd.DataFrame,
    batch_name: str,
    unique_key: str = "transaction_id",
) -> dict:
    """Record valid transaction IDs after successful batch processing."""

    if unique_key not in df.columns:
        raise ValueError(f"Unique key column not found: {unique_key}")

    existing_ids = load_processed_transaction_ids()

    batch_ids = {
        str(transaction_id)
        for transaction_id in df[unique_key].dropna()
    }
    new_ids = batch_ids - existing_ids
    existing_ids.update(new_ids)

    ensure_directory(AUDIT_DIRECTORY)

    audit_data = {
        "updated_at": get_utc_timestamp(),
        "last_batch_name": batch_name,
        "transaction_ids": sorted(existing_ids),
    }

    with AUDIT_FILE.open("w", encoding="utf-8") as file:
        json.dump(audit_data, file, indent=4)

    return {
        "batch_name": batch_name,
        "new_unique_ids": len(new_ids),
        "total_unique_ids": len(existing_ids),
    }
