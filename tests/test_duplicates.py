import pandas as pd
import pytest

from src.validation.duplicate_checks import check_duplicate_transactions


def test_duplicate_check_passes_with_unique_ids():
    df = pd.DataFrame({
        "transaction_id": [1001, 1002, 1003],
        "amount": [100, 200, 300],
    })

    duplicate_mask, report = check_duplicate_transactions(df)

    assert report["status"] == "PASSED"
    assert report["duplicate_record_count"] == 0
    assert not duplicate_mask.any()


def test_duplicate_check_detects_repeated_ids():
    df = pd.DataFrame({
        "transaction_id": [1001, 1002, 1001],
        "amount": [100, 200, 150],
    })

    duplicate_mask, report = check_duplicate_transactions(df)

    assert report["status"] == "FAILED"
    assert report["duplicate_record_count"] == 2
    assert report["unique_duplicate_ids"] == 1
    assert duplicate_mask.sum() == 2


def test_duplicate_check_detects_multiple_occurrences():
    df = pd.DataFrame({
        "transaction_id": [1001, 1001, 1001, 1002],
        "amount": [100, 150, 200, 300],
    })

    duplicate_mask, report = check_duplicate_transactions(df)

    assert report["duplicate_record_count"] == 3
    assert report["unique_duplicate_ids"] == 1
    assert duplicate_mask.sum() == 3


def test_duplicate_check_rejects_missing_unique_key():
    df = pd.DataFrame({
        "customer_id": [101, 102, 103],
        "amount": [100, 200, 300],
    })

    with pytest.raises(
        ValueError,
        match="Unique key column not found",
    ):
        check_duplicate_transactions(df)


def test_duplicate_check_supports_custom_unique_key():
    df = pd.DataFrame({
        "customer_id": [101, 102, 101],
        "transaction_id": [1001, 1002, 1003],
    })

    duplicate_mask, report = check_duplicate_transactions(
        df,
        unique_key="customer_id",
    )

    assert report["status"] == "FAILED"
    assert report["duplicate_record_count"] == 2
    assert report["unique_duplicate_ids"] == 1
    assert duplicate_mask.tolist() == [True, False, True]
