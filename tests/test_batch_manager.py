
import pandas as pd

from src.incremental import batch_manager

EXPECTED_COLUMNS = [
    "transaction_id",
    "transaction_date",
    "customer_id",
    "account_type",
    "transaction_type",
    "amount",
    "currency",
    "merchant",
    "transaction_status",
]


def create_valid_batch(path, rows=2):
    """Create a small CSV with the expected transaction schema."""
    data = {
        "transaction_id": list(range(1001, 1001 + rows)),
        "transaction_date": ["12/01/2026"] * rows,
        "customer_id": list(range(101, 101 + rows)),
        "account_type": ["Savings"] * rows,
        "transaction_type": ["Credit"] * rows,
        "amount": [100.0] * rows,
        "currency": ["USD"] * rows,
        "merchant": ["Shop A"] * rows,
        "transaction_status": ["Completed"] * rows,
    }

    pd.DataFrame(data).to_csv(path, index=False)
    return path


def test_get_batch_configuration(monkeypatch):
    expected_batches = {
        "batch_001": 100,
        "batch_002": 200,
    }

    monkeypatch.setattr(
        batch_manager,
        "load_yaml",
        lambda path: {
            "batch_processing": {
                "batches": expected_batches,
            }
        },
    )

    result = batch_manager.get_batch_configuration()

    assert result == expected_batches


def test_discover_batches_finds_existing_files(tmp_path, monkeypatch):
    batches = {
        "batch_001": 2,
        "batch_002": 3,
    }

    for batch_name in batches:
        batch_directory = tmp_path / batch_name
        batch_directory.mkdir()

        create_valid_batch(
            batch_directory / f"transactions_{batch_name}.csv",
            rows=2,
        )

    monkeypatch.setattr(
        batch_manager,
        "INCREMENTAL_DATA_DIR",
        tmp_path,
    )
    monkeypatch.setattr(
        batch_manager,
        "get_batch_configuration",
        lambda: batches,
    )

    result = batch_manager.discover_batches()

    assert len(result) == 2
    assert all(item["exists"] for item in result)
    assert result[0]["batch_name"] == "batch_001"


def test_discover_batches_identifies_missing_files(tmp_path, monkeypatch):
    batches = {"batch_001": 2}

    monkeypatch.setattr(
        batch_manager,
        "INCREMENTAL_DATA_DIR",
        tmp_path,
    )
    monkeypatch.setattr(
        batch_manager,
        "get_batch_configuration",
        lambda: batches,
    )

    result = batch_manager.discover_batches()

    assert len(result) == 1
    assert result[0]["exists"] is False
    assert result[0]["expected_rows"] == 2


def test_validate_batch_success(tmp_path):
    batch_file = create_valid_batch(
        tmp_path / "valid_batch.csv",
        rows=2,
    )

    batch = {
        "batch_name": "batch_001",
        "file_path": batch_file,
        "expected_rows": 2,
    }

    result = batch_manager.validate_batch(batch)

    assert result["status"] == "PASSED"
    assert result["exists"] is True
    assert result["actual_rows"] == 2
    assert result["schema_valid"] is True
    assert result["row_count_valid"] is True


def test_validate_batch_missing_file(tmp_path):
    batch = {
        "batch_name": "batch_missing",
        "file_path": tmp_path / "missing.csv",
        "expected_rows": 2,
    }

    result = batch_manager.validate_batch(batch)

    assert result["status"] == "FAILED"
    assert result["exists"] is False
    assert "error" in result


def test_validate_batch_rejects_incorrect_schema(tmp_path):
    batch_file = tmp_path / "wrong_schema.csv"

    pd.DataFrame({
        "transaction_id": [1001, 1002],
        "wrong_column": ["A", "B"],
    }).to_csv(batch_file, index=False)

    batch = {
        "batch_name": "batch_wrong_schema",
        "file_path": batch_file,
        "expected_rows": 2,
    }

    result = batch_manager.validate_batch(batch)

    assert result["status"] == "FAILED"
    assert result["schema_valid"] is False
    assert result["row_count_valid"] is True


def test_validate_batch_rejects_incorrect_row_count(tmp_path):
    batch_file = create_valid_batch(
        tmp_path / "wrong_count.csv",
        rows=2,
    )

    batch = {
        "batch_name": "batch_wrong_count",
        "file_path": batch_file,
        "expected_rows": 5,
    }

    result = batch_manager.validate_batch(batch)

    assert result["status"] == "FAILED"
    assert result["schema_valid"] is True
    assert result["actual_rows"] == 2
    assert result["row_count_valid"] is False


def test_validate_batch_handles_unreadable_csv(tmp_path):
    batch_file = tmp_path / "unreadable.csv"
    batch_file.write_text(
        '"transaction_id","transaction_date"\n"unfinished',
        encoding="utf-8",
    )

    batch = {
        "batch_name": "batch_unreadable",
        "file_path": batch_file,
        "expected_rows": 1,
    }

    result = batch_manager.validate_batch(batch)

    assert result["status"] == "FAILED"
    assert "error" in result


def test_validate_all_batches_summary(tmp_path, monkeypatch):
    first_file = create_valid_batch(
        tmp_path / "batch_001.csv",
        rows=2,
    )
    second_file = create_valid_batch(
        tmp_path / "batch_002.csv",
        rows=3,
    )

    batches = [
        {
            "batch_name": "batch_001",
            "file_path": first_file,
            "expected_rows": 2,
            "exists": True,
        },
        {
            "batch_name": "batch_002",
            "file_path": second_file,
            "expected_rows": 5,
            "exists": True,
        },
    ]

    monkeypatch.setattr(
        batch_manager,
        "discover_batches",
        lambda: batches,
    )

    report = batch_manager.validate_all_batches()

    assert report["total_batches"] == 2
    assert report["passed_batches"] == 1
    assert report["failed_batches"] == 1
    assert report["total_expected_records"] == 7
    assert report["total_actual_records"] == 5
    assert len(report["results"]) == 2
