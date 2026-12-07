
import csv

import pandas as pd
import pytest

from src.data_generation import generate_batches as generator
from src.data_generation.inject_quality_issues import inject_quality_issues


def create_initial_csv(file_path, transaction_ids=None):
    """Create a small initial CSV for testing."""
    transaction_ids = transaction_ids or [1001, 1002]

    with file_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=generator.COLUMNS,
        )
        writer.writeheader()

        for transaction_id in transaction_ids:
            writer.writerow({
                "transaction_id": transaction_id,
                "transaction_date": "12/01/2026",
                "customer_id": 101,
                "account_type": "Savings",
                "transaction_type": "Credit",
                "amount": 100.0,
                "currency": "USD",
                "merchant": "Amazon",
                "transaction_status": "Completed",
            })


def test_get_max_transaction_id(tmp_path):
    source_file = tmp_path / "initial.csv"
    create_initial_csv(source_file, [1001, 1005, 1003])

    result = generator.get_max_transaction_id(source_file)

    assert result == 1005


def test_get_max_transaction_id_rejects_incorrect_schema(tmp_path):
    source_file = tmp_path / "incorrect.csv"
    source_file.write_text(
        "id,amount\n1001,50\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Unexpected CSV columns"):
        generator.get_max_transaction_id(source_file)


def test_generate_transaction_has_expected_columns():
    record = generator.generate_transaction(5001)

    assert list(record.keys()) == generator.COLUMNS
    assert record["transaction_id"] == 5001
    assert record["currency"] == "USD"
    assert record["account_type"] in (
        generator.ACCOUNT_TYPES + ["InvalidAccount"]
    )
    assert record["transaction_type"] in generator.TRANSACTION_TYPES
    assert record["transaction_status"] in (
        generator.STATUSES + ["InvalidStatus"]
    )


def test_generate_batch_writes_expected_rows(tmp_path, monkeypatch):
    monkeypatch.setattr(generator, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(generator, "DUPLICATE_RATE", 0.2)
    monkeypatch.setattr(generator, "RESERVOIR_SIZE", 5)

    next_id, reservoir = generator.generate_batch(
        batch_name="batch_001",
        row_count=10,
        next_id=2001,
        previous_reservoir=[],
    )

    output_file = (
        tmp_path
        / "data"
        / "raw"
        / "incremental"
        / "batch_001"
        / "transactions_batch_001.csv"
    )

    with output_file.open(
        "r",
        encoding="utf-8",
        newline="",
    ) as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 10
    assert next_id == 2009
    assert len(reservoir) == 5

    transaction_ids = [
        int(row["transaction_id"]) for row in rows
    ]

    assert len(set(transaction_ids)) < len(transaction_ids)


def test_generate_batch_adds_cross_batch_duplicates(tmp_path, monkeypatch):
    monkeypatch.setattr(generator, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(generator, "DUPLICATE_RATE", 0.2)
    monkeypatch.setattr(generator, "RESERVOIR_SIZE", 5)

    previous_reservoir = [
        {
            "transaction_id": 9001,
            "transaction_date": "12/01/2026",
            "customer_id": 101,
            "account_type": "Savings",
            "transaction_type": "Credit",
            "amount": 100.0,
            "currency": "USD",
            "merchant": "Amazon",
            "transaction_status": "Completed",
        }
    ]

    generator.generate_batch(
        batch_name="batch_002",
        row_count=10,
        next_id=3001,
        previous_reservoir=previous_reservoir,
    )

    output_file = (
        tmp_path
        / "data"
        / "raw"
        / "incremental"
        / "batch_002"
        / "transactions_batch_002.csv"
    )

    with output_file.open(
        "r",
        encoding="utf-8",
        newline="",
    ) as file:
        rows = list(csv.DictReader(file))

    transaction_ids = [
        int(row["transaction_id"]) for row in rows
    ]

    assert len(rows) == 10
    assert 9001 in transaction_ids


def test_main_generates_configured_batches(tmp_path, monkeypatch):
    initial_file = tmp_path / "initial.csv"
    create_initial_csv(initial_file, [1001, 1002])

    monkeypatch.setattr(generator, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(generator, "INITIAL_FILE", initial_file)
    monkeypatch.setattr(
        generator,
        "BATCHES",
        {
            "batch_001": 10,
            "batch_002": 10,
        },
    )
    monkeypatch.setattr(generator, "DUPLICATE_RATE", 0.1)
    monkeypatch.setattr(generator, "RESERVOIR_SIZE", 5)

    generator.main()

    batch_001 = (
        tmp_path / "data/raw/incremental/batch_001/"
        / "transactions_batch_001.csv"
    )
    batch_002 = (
        tmp_path / "data/raw/incremental/batch_002/"
        / "transactions_batch_002.csv"
    )

    assert batch_001.exists()
    assert batch_002.exists()


def test_main_rejects_missing_initial_dataset(tmp_path, monkeypatch):
    monkeypatch.setattr(
        generator,
        "INITIAL_FILE",
        tmp_path / "missing.csv",
    )

    with pytest.raises(FileNotFoundError, match="Initial dataset not found"):
        generator.main()
def create_clean_dataset(file_path, rows=200):
    """Create a clean transaction dataset for testing."""
    df = pd.DataFrame({
        "transaction_id": range(1001, 1001 + rows),
        "transaction_date": ["12/01/2026"] * rows,
        "customer_id": range(2001, 2001 + rows),
        "account_type": ["Savings"] * rows,
        "transaction_type": ["Credit"] * rows,
        "amount": [100.0] * rows,
        "currency": ["USD"] * rows,
        "merchant": ["Amazon"] * rows,
        "transaction_status": ["Completed"] * rows,
    })

    df.to_csv(file_path, index=False)


def test_inject_quality_issues_creates_dirty_dataset(tmp_path):
    input_file = tmp_path / "clean.csv"
    output_file = tmp_path / "output" / "dirty.csv"

    create_clean_dataset(input_file)

    result = inject_quality_issues(
        input_file,
        output_file,
        seed=123,
    )

    assert output_file.exists()
    assert result["original_rows"] == 200
    assert result["output_rows"] == 202
    assert result["duplicate_records_added"] == 2


def test_inject_quality_issues_adds_expected_data_problems(tmp_path):
    input_file = tmp_path / "clean.csv"
    output_file = tmp_path / "dirty.csv"

    create_clean_dataset(input_file)

    inject_quality_issues(input_file, output_file, seed=123)

    dirty_df = pd.read_csv(output_file)

    assert dirty_df["customer_id"].isna().sum() == 4
    assert dirty_df["merchant"].isna().sum() == 1
    assert (dirty_df["amount"] < 0).sum() == 1
    assert (dirty_df["transaction_date"] == "01/01/2099").sum() == 1
    assert (dirty_df["account_type"] == "Unknown").sum() == 1
    assert (dirty_df["transaction_status"] == "Unknown").sum() == 1


def test_inject_quality_issues_rejects_missing_input(tmp_path):
    missing_file = tmp_path / "missing.csv"
    output_file = tmp_path / "dirty.csv"

    with pytest.raises(FileNotFoundError, match="Input file not found"):
        inject_quality_issues(missing_file, output_file)


def test_inject_quality_issues_rejects_missing_columns(tmp_path):
    input_file = tmp_path / "incomplete.csv"
    output_file = tmp_path / "dirty.csv"

    pd.DataFrame({
        "transaction_id": [1001],
        "amount": [100.0],
    }).to_csv(input_file, index=False)

    with pytest.raises(ValueError, match="missing columns"):
        inject_quality_issues(input_file, output_file)


def test_inject_quality_issues_rejects_empty_dataset(tmp_path):
    input_file = tmp_path / "empty.csv"
    output_file = tmp_path / "dirty.csv"

    pd.DataFrame(columns=[
        "transaction_id",
        "transaction_date",
        "customer_id",
        "account_type",
        "transaction_type",
        "amount",
        "currency",
        "merchant",
        "transaction_status",
    ]).to_csv(input_file, index=False)

    with pytest.raises(ValueError, match="contains no records"):
        inject_quality_issues(input_file, output_file)


def test_inject_quality_issues_is_reproducible(tmp_path):
    input_file = tmp_path / "clean.csv"
    output_one = tmp_path / "dirty_one.csv"
    output_two = tmp_path / "dirty_two.csv"

    create_clean_dataset(input_file)

    inject_quality_issues(input_file, output_one, seed=456)
    inject_quality_issues(input_file, output_two, seed=456)

    df_one = pd.read_csv(output_one)
    df_two = pd.read_csv(output_two)

    pd.testing.assert_frame_equal(df_one, df_two)
