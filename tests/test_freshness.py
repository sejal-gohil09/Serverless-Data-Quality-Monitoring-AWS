
import pandas as pd
import pytest

from src.validation.freshness_checks import check_data_freshness


def test_freshness_passes_for_recent_dates():
    df = pd.DataFrame({
        "transaction_date": [
            "12/01/2026",
            "11/30/2026",
        ]
    })

    report = check_data_freshness(
        df,
        reference_date="2026-12-02",
    )

    assert report["status"] == "PASSED"
    assert report["missing_or_invalid_dates"] == 0
    assert report["future_dates"] == 0
    assert report["stale_dates"] == 0


def test_freshness_detects_missing_and_invalid_dates():
    df = pd.DataFrame({
        "transaction_date": [
            None,
            "invalid-date",
        ]
    })

    report = check_data_freshness(
        df,
        reference_date="2026-12-02",
    )

    assert report["status"] == "FAILED"
    assert report["missing_or_invalid_dates"] == 2


def test_freshness_detects_future_dates():
    df = pd.DataFrame({
        "transaction_date": ["12/31/2026"]
    })

    report = check_data_freshness(
        df,
        reference_date="2026-12-02",
    )

    assert report["future_dates"] == 1
    assert report["status"] == "FAILED"


def test_freshness_detects_stale_dates():
    df = pd.DataFrame({
        "transaction_date": ["01/01/2024"]
    })

    report = check_data_freshness(
        df,
        reference_date="2026-12-02",
        max_age_days=365,
    )

    assert report["stale_dates"] == 1
    assert report["status"] == "FAILED"



def test_freshness_rejects_missing_date_column():
    df = pd.DataFrame({
        "transaction_id": [1001, 1002]
    })

    with pytest.raises(
        ValueError,
        match="Date column not found",
    ):
        check_data_freshness(df)


def test_freshness_supports_custom_date_column():
    df = pd.DataFrame({
        "payment_date": ["12/01/2026", "11/30/2026"]
    })

    report = check_data_freshness(
        df,
        date_column="payment_date",
        reference_date="2026-12-02",
    )

    assert report["status"] == "PASSED"
    assert report["total_records"] == 2


def test_freshness_supports_timestamp_reference_date():
    df = pd.DataFrame({
        "transaction_date": ["12/01/2026"]
    })

    report = check_data_freshness(
        df,
        reference_date=pd.Timestamp("2026-12-02"),
    )

    assert report["status"] == "PASSED"
    assert report["reference_date"] == "2026-12-02"


def test_freshness_accepts_date_at_maximum_age_boundary():
    df = pd.DataFrame({
        "transaction_date": ["12/02/2025"]
    })

    report = check_data_freshness(
        df,
        reference_date="2026-12-02",
        max_age_days=365,
    )

    assert report["stale_dates"] == 0
    assert report["status"] == "PASSED"

def test_freshness_converts_string_reference_date():
    df = pd.DataFrame({
        "transaction_date": ["12/01/2026"]
    })

    report = check_data_freshness(
        df,
        reference_date="2026-12-02",
    )

    assert report["reference_date"] == "2026-12-02"
    assert report["status"] == "PASSED"

def test_freshness_uses_current_date_when_reference_date_is_none():
    df = pd.DataFrame({
        "transaction_date": ["12/01/2026"]
    })

    report = check_data_freshness(df)

    assert report["reference_date"] == str(
        pd.Timestamp.now(tz="UTC").date()
    )