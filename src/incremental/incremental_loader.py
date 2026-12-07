
from pathlib import Path

import pandas as pd

from src.common.constants import EXPECTED_COLUMNS
from src.incremental.idempotency import (
    is_batch_processed,
    record_processed_batch,
)
from src.ingestion.file_loader import load_csv_file


def load_incremental_batch(
    file_path: str | Path,
    batch_name: str,
    record_success: bool = False,
) -> tuple[pd.DataFrame, dict]:
    """Load and validate an incremental batch.

    By default, successful loading does not mark the batch as processed.
    Set record_success=True only after downstream processing succeeds.
    """

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"Batch file not found: {path}")

    if is_batch_processed(path):
        return pd.DataFrame(), {
            "batch_name": batch_name,
            "status": "SKIPPED",
            "reason": "Batch content was already processed.",
            "row_count": 0,
        }

    df = load_csv_file(path)

    actual_columns = list(df.columns)

    if actual_columns != EXPECTED_COLUMNS:
        raise ValueError(
            "Incremental batch schema mismatch. "
            f"Expected: {EXPECTED_COLUMNS}; "
            f"Received: {actual_columns}"
        )

    report = {
        "batch_name": batch_name,
        "status": "LOADED",
        "reason": "Batch loaded successfully.",
        "row_count": len(df),
        "column_count": len(df.columns),
    }

    if record_success:
        record_processed_batch(path, batch_name)
        report["status"] = "SUCCESS"

    return df, report
