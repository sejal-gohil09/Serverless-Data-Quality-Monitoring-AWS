import pandas as pd
import pytest

from src.validation.null_checks import check_null_values


def test_null_check_passes_when_no_values_are_missing():
    df = pd.DataFrame({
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

    report = check_null_values(df)

    assert report["status"] == "PASSED"
    assert report["total_missing_values"] == 0


def test_null_check_detects_missing_values():
    df = pd.DataFrame({
        "transaction_id": [1001, 1002],
        "transaction_date": ["01/01/2026", "02/01/2026"],
        "customer_id": [None, 102],
        "account_type": ["Savings", "Checking"],
        "transaction_type": ["Credit", "Debit"],
        "amount": [100.0, 200.0],
        "currency": ["USD", "USD"],
        "merchant": ["Store A", None],
        "transaction_status": ["Completed", "Pending"],
    })

    report = check_null_values(df)

    assert report["status"] == "FAILED"
    assert report["total_missing_values"] == 2
    assert report["columns_with_missing_values"]["customer_id"] == 1
    assert report["columns_with_missing_values"]["merchant"] == 1


def test_null_check_detects_blank_strings():
    df = pd.DataFrame({
        "transaction_id": [1001, 1002],
        "transaction_date": ["01/01/2026", "02/01/2026"],
        "customer_id": [101, 102],
        "account_type": ["Savings", "Checking"],
        "transaction_type": ["Credit", "Debit"],
        "amount": [100.0, 200.0],
        "currency": ["USD", "USD"],
        "merchant": ["   ", "Store B"],
        "transaction_status": ["Completed", "Pending"],
    })

    report = check_null_values(df)

    assert report["status"] == "FAILED"
    assert report["columns_with_missing_values"]["merchant"] == 1


def test_null_check_rejects_missing_required_columns():
    df = pd.DataFrame({
        "transaction_id": [1001, 1002],
        "customer_id": [101, 102],
    })

    with pytest.raises(
        ValueError,
        match="Required columns are missing",
    ):
        check_null_values(
            df,
            required_columns=["transaction_id", "merchant"],
        )


def test_null_check_supports_custom_required_columns():
    df = pd.DataFrame({
        "transaction_id": [1001, 1002],
        "customer_id": [101, None],
        "merchant": ["Store A", None],
    })

    report = check_null_values(
        df,
        required_columns=["transaction_id"],
    )

    assert report["status"] == "PASSED"
    assert report["total_missing_values"] == 0
    assert report["columns_with_missing_values"] == {}