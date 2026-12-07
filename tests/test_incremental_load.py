
import pandas as pd

from src.incremental.idempotency import reset_processed_batches
from src.incremental.incremental_loader import load_incremental_batch


def test_load_incremental_batch_success(tmp_path):
    reset_processed_batches()

    batch_file = tmp_path / "batch_001.csv"

    pd.DataFrame({
        "transaction_id": [1001, 1002],
        "transaction_date": ["12/01/2026", "12/02/2026"],
        "customer_id": [101, 102],
        "account_type": ["Savings", "Checking"],
        "transaction_type": ["Credit", "Debit"],
        "amount": [100.0, 200.0],
        "currency": ["USD", "USD"],
        "merchant": ["Shop A", "Shop B"],
        "transaction_status": ["Completed", "Pending"],
    }).to_csv(batch_file, index=False)

    df, report = load_incremental_batch(
        batch_file,
        "batch_001",
    )

    assert len(df) == 2
    assert report["status"] == "LOADED"
    assert report["row_count"] == 2


def test_load_incremental_batch_rejects_missing_file(tmp_path):
    reset_processed_batches()

    missing_file = tmp_path / "missing.csv"

    try:
        load_incremental_batch(missing_file, "batch_missing")
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("Expected FileNotFoundError")


def test_incremental_batch_is_not_recorded_before_success(tmp_path):
    reset_processed_batches()

    batch_file = tmp_path / "batch_002.csv"

    pd.DataFrame({
        "transaction_id": [2001],
        "transaction_date": ["12/02/2026"],
        "customer_id": [201],
        "account_type": ["Savings"],
        "transaction_type": ["Credit"],
        "amount": [150.0],
        "currency": ["USD"],
        "merchant": ["Shop C"],
        "transaction_status": ["Completed"],
    }).to_csv(batch_file, index=False)

    df, report = load_incremental_batch(
        batch_file,
        "batch_002",
        record_success=False,
    )

    assert len(df) == 1
    assert report["status"] == "LOADED"


def test_incremental_batch_skips_already_processed_file(tmp_path):
    reset_processed_batches()

    batch_file = tmp_path / "batch_003.csv"

    pd.DataFrame({
        "transaction_id": [3001],
        "transaction_date": ["12/02/2026"],
        "customer_id": [301],
        "account_type": ["Checking"],
        "transaction_type": ["Debit"],
        "amount": [250.0],
        "currency": ["USD"],
        "merchant": ["Shop D"],
        "transaction_status": ["Completed"],
    }).to_csv(batch_file, index=False)

    load_incremental_batch(
        batch_file,
        "batch_003",
        record_success=True,
    )

    df, report = load_incremental_batch(
        batch_file,
        "batch_003",
    )

    assert df.empty
    assert report["status"] == "SKIPPED"

    reset_processed_batches()
