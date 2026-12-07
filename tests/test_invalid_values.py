import pandas as pd
import pytest

from src.common.constants import QUALITY_RULES_FILE
from src.common.utils import load_yaml
from src.validation import invalid_value_checks
from src.validation.invalid_value_checks import check_invalid_values


def create_valid_transactions():
    return pd.DataFrame({
        "transaction_id": [1001, 1002],
        "transaction_date": ["01/01/2026", "02/01/2026"],
        "customer_id": [101, 102],
        "account_type": ["Savings", "Checking"],
        "transaction_type": ["Credit", "Debit"],
        "amount": [100.0, 200.0],
        "currency": ["USD", "USD"],
        "merchant": ["Store A", "Store B"],
        "transaction_status": ["Completed", "Pending"],
    })


def test_invalid_value_check_passes_for_valid_records():
    df = create_valid_transactions()

    report = check_invalid_values(df)

    assert report["status"] == "PASSED"
    assert report["total_invalid_values"] == 0


def test_invalid_value_check_detects_negative_amount():
    df = create_valid_transactions()
    df.loc[0, "amount"] = -50

    report = check_invalid_values(df)

    assert report["status"] == "FAILED"
    assert report["invalid_counts"]["negative_amount"] == 1


def test_invalid_value_check_detects_invalid_account_type():
    df = create_valid_transactions()
    df.loc[0, "account_type"] = "Unknown"

    report = check_invalid_values(df)

    assert report["status"] == "FAILED"
    assert report["invalid_counts"]["invalid_account_type"] == 1


def test_invalid_value_check_detects_invalid_status():
    df = create_valid_transactions()
    df.loc[0, "transaction_status"] = "Unknown"

    report = check_invalid_values(df)

    assert report["status"] == "FAILED"
    assert report["invalid_counts"]["invalid_transaction_status"] == 1

def test_invalid_value_check_detects_invalid_transaction_type():
    df = create_valid_transactions()
    df.loc[0, "transaction_type"] = "Transfer"

    report = check_invalid_values(df)

    assert report["status"] == "FAILED"
    assert report["invalid_counts"]["invalid_transaction_type"] == 1


def test_invalid_value_check_detects_invalid_currency():
    df = create_valid_transactions()
    df.loc[0, "currency"] = "EUR"

    report = check_invalid_values(df)

    assert report["status"] == "FAILED"
    assert report["invalid_counts"]["invalid_currency"] == 1


def test_invalid_value_check_ignores_null_allowed_value_fields():
    df = create_valid_transactions()
    df.loc[0, "account_type"] = None
    df.loc[1, "transaction_status"] = None

    report = check_invalid_values(df)

    assert report["invalid_counts"] == {}
    assert report["total_invalid_values"] == 0


def test_invalid_value_check_rejects_missing_required_columns():
    df = create_valid_transactions().drop(columns=["currency"])

    with pytest.raises(
        ValueError,
        match="Required columns are missing",
    ):
        check_invalid_values(df)


def test_invalid_value_check_respects_disabled_rules(monkeypatch):
    config = load_yaml(QUALITY_RULES_FILE)

    config["quality_framework"]["rules"]["account_type"]["enabled"] = False

    monkeypatch.setattr(
        invalid_value_checks,
        "load_yaml",
        lambda rules_path: config,
    )

    df = create_valid_transactions()
    df.loc[0, "account_type"] = "Unknown"

    report = check_invalid_values(df)

    assert report["status"] == "PASSED"
    assert "invalid_account_type" not in report["invalid_counts"]