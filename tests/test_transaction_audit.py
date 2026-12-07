
import pandas as pd
import pytest

from src.incremental import transaction_audit


@pytest.fixture
def temporary_audit_file(tmp_path, monkeypatch):
    audit_file = tmp_path / "processed_transaction_ids.json"

    monkeypatch.setattr(
        transaction_audit,
        "AUDIT_FILE",
        audit_file,
    )

    monkeypatch.setattr(
        transaction_audit,
        "AUDIT_DIRECTORY",
        tmp_path,
    )

    return audit_file


def test_record_transaction_ids(temporary_audit_file):
    df = pd.DataFrame({
        "transaction_id": [1001, 1002, 1003],
    })

    result = transaction_audit.record_transaction_ids(
        df,
        "batch_001",
    )

    assert result["new_unique_ids"] == 3
    assert result["total_unique_ids"] == 3
    assert temporary_audit_file.exists()


def test_detect_cross_batch_duplicates(temporary_audit_file):
    first_batch = pd.DataFrame({
        "transaction_id": [1001, 1002, 1003],
    })

    transaction_audit.record_transaction_ids(
        first_batch,
        "batch_001",
    )

    second_batch = pd.DataFrame({
        "transaction_id": [1003, 1004, 1005],
    })

    duplicate_mask, report = (
        transaction_audit.find_cross_batch_duplicates(
            second_batch
        )
    )

    assert duplicate_mask.tolist() == [True, False, False]
    assert report["status"] == "FAILED"
    assert report["duplicate_record_count"] == 1
    assert report["unique_duplicate_ids"] == 1


def test_new_transaction_ids_pass(temporary_audit_file):
    first_batch = pd.DataFrame({
        "transaction_id": [1001, 1002],
    })

    transaction_audit.record_transaction_ids(
        first_batch,
        "batch_001",
    )

    second_batch = pd.DataFrame({
        "transaction_id": [1003, 1004],
    })

    duplicate_mask, report = (
        transaction_audit.find_cross_batch_duplicates(
            second_batch
        )
    )

    assert not duplicate_mask.any()
    assert report["status"] == "PASSED"


def test_missing_transaction_id_column_raises_error(
    temporary_audit_file,
):
    df = pd.DataFrame({
        "customer_id": [101, 102],
    })

    with pytest.raises(
        ValueError,
        match="Unique key column not found",
    ):
        transaction_audit.find_cross_batch_duplicates(df)

def test_new_unique_ids_excludes_previously_processed_ids(
    temporary_audit_file,
):
    first_batch = pd.DataFrame({
        "transaction_id": [1001, 1002],
    })

    transaction_audit.record_transaction_ids(
        first_batch,
        "batch_001",
    )

    second_batch = pd.DataFrame({
        "transaction_id": [1002, 1003, 1004],
    })

    result = transaction_audit.record_transaction_ids(
        second_batch,
        "batch_002",
    )

    assert result["new_unique_ids"] == 2
    assert result["total_unique_ids"] == 4