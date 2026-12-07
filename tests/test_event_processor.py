
import pandas as pd

from src.common.constants import EXPECTED_COLUMNS
from src.orchestration.event_processor import process_file_event


def create_valid_csv(tmp_path):
    """Create a small CSV with the expected transaction schema."""

    data = {
        "transaction_id": [1001, 1002],
        "transaction_date": ["01/01/2026", "02/01/2026"],
        "customer_id": [101, 102],
        "account_type": ["Savings", "Checking"],
        "transaction_type": ["Credit", "Debit"],
        "amount": [250.50, 100.00],
        "currency": ["USD", "USD"],
        "merchant": ["Amazon", "Walmart"],
        "transaction_status": ["Completed", "Pending"],
    }

    file_path = tmp_path / "valid_transactions.csv"
    pd.DataFrame(data, columns=EXPECTED_COLUMNS).to_csv(
        file_path,
        index=False,
    )

    return file_path


def test_valid_file_event_returns_success(tmp_path):
    file_path = create_valid_csv(tmp_path)

    result = process_file_event(file_path)

    assert result["event"] == "file_received"
    assert result["file_name"] == "valid_transactions.csv"
    assert result["status"] == "SUCCESS"
    assert result["records_received"] == 2
    assert result["schema_status"] == "PASSED"
    assert result["error"] is None


def test_missing_file_returns_failure(tmp_path):
    file_path = tmp_path / "missing.csv"

    result = process_file_event(file_path)

    assert result["status"] == "FAILED"
    assert result["records_received"] == 0
    assert result["schema_status"] == "NOT_CHECKED"
    assert result["error"] is not None


def test_empty_file_returns_failure(tmp_path):
    file_path = tmp_path / "empty.csv"
    file_path.write_text("", encoding="utf-8")

    result = process_file_event(file_path)

    assert result["status"] == "FAILED"
    assert result["records_received"] == 0
    assert result["schema_status"] == "NOT_CHECKED"
    assert result["error"] is not None


def test_invalid_schema_returns_failure(tmp_path):
    file_path = tmp_path / "invalid_schema.csv"

    pd.DataFrame({
        "transaction_id": [1001],
        "customer_name": ["Test Customer"],
        "amount": [250.50],
    }).to_csv(file_path, index=False)

    result = process_file_event(file_path)

    assert result["status"] == "FAILED"
    assert result["records_received"] == 1
    assert result["schema_status"] == "FAILED"
    assert result["error"] == (
        "Incoming file failed schema validation."
    )
