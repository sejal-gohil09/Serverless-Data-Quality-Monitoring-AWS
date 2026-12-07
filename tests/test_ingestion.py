
import pandas as pd
import pytest

from src.ingestion.file_loader import (
    load_and_validate_csv,
    load_csv_file,
    validate_columns,
)


def test_load_csv_file_success(tmp_path):
    csv_file = tmp_path / "transactions.csv"

    pd.DataFrame({
        "transaction_id": [1, 2],
        "amount": [100.0, 200.0],
    }).to_csv(csv_file, index=False)

    df = load_csv_file(csv_file)

    assert len(df) == 2
    assert list(df.columns) == ["transaction_id", "amount"]


def test_load_csv_file_missing_file(tmp_path):
    missing_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        load_csv_file(missing_file)


def test_load_csv_file_empty_file(tmp_path):
    empty_file = tmp_path / "empty.csv"
    empty_file.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="empty"):
        load_csv_file(empty_file)


def test_validate_columns_success():
    df = pd.DataFrame(columns=[
        "transaction_id",
        "transaction_date",
    ])

    result = validate_columns(
        df,
        expected_columns=["transaction_id", "transaction_date"],
    )

    assert result["valid"] is True
    assert result["missing_columns"] == []
    assert result["additional_columns"] == []


def test_validate_columns_detects_missing_column():
    df = pd.DataFrame(columns=["transaction_id"])

    result = validate_columns(
        df,
        expected_columns=["transaction_id", "amount"],
    )

    assert result["valid"] is False
    assert result["missing_columns"] == ["amount"]


def test_validate_columns_detects_additional_column():
    df = pd.DataFrame(columns=[
        "transaction_id",
        "amount",
        "extra_column",
    ])

    result = validate_columns(
        df,
        expected_columns=["transaction_id", "amount"],
    )

    assert result["valid"] is False
    assert result["additional_columns"] == ["extra_column"]


def test_load_and_validate_csv_success(tmp_path):
    csv_file = tmp_path / "valid_transactions.csv"

    pd.DataFrame({
        "transaction_id": [1, 2],
        "transaction_date": ["12/01/2026", "12/02/2026"],
        "customer_id": [101, 102],
        "account_type": ["Savings", "Checking"],
        "transaction_type": ["Credit", "Debit"],
        "amount": [100.0, 200.0],
        "currency": ["USD", "USD"],
        "merchant": ["Shop A", "Shop B"],
        "transaction_status": ["Completed", "Pending"],
    }).to_csv(csv_file, index=False)

    df, report = load_and_validate_csv(csv_file)

    assert len(df) == 2
    assert report["schema_valid"] is True
    assert report["row_count"] == 2
    assert report["column_count"] == 9
