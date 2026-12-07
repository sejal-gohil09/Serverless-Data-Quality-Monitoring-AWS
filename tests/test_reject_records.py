
import pandas as pd

from src.processing.reject_records import save_rejected_records


def test_saves_rejected_records_successfully(tmp_path):
    rejected_df = pd.DataFrame({
        "transaction_id": [1001, 1002],
        "amount": [-50, 100],
        "rejection_reason": [
            "Negative transaction amount",
            "Missing required field",
        ],
    })

    result = save_rejected_records(
        rejected_df,
        output_directory=tmp_path,
        batch_name="batch_001",
    )

    output_file = tmp_path / "batch_001_rejected.csv"

    assert result["status"] == "SUCCESS"
    assert result["batch_name"] == "batch_001"
    assert result["rejected_records"] == 2
    assert output_file.exists()


def test_saved_csv_contains_correct_records(tmp_path):
    rejected_df = pd.DataFrame({
        "transaction_id": [2001, 2002],
        "amount": [-20, -30],
    })

    save_rejected_records(
        rejected_df,
        output_directory=tmp_path,
        batch_name="batch_002",
    )

    saved_df = pd.read_csv(tmp_path / "batch_002_rejected.csv")

    pd.testing.assert_frame_equal(saved_df, rejected_df)


def test_creates_output_directory_if_missing(tmp_path):
    output_directory = tmp_path / "new" / "rejected"

    rejected_df = pd.DataFrame({
        "transaction_id": [3001],
        "amount": [-100],
    })

    result = save_rejected_records(
        rejected_df,
        output_directory=output_directory,
        batch_name="batch_003",
    )

    assert output_directory.exists()
    assert result["rejected_records"] == 1


def test_saves_empty_rejected_dataframe(tmp_path):
    rejected_df = pd.DataFrame({
        "transaction_id": pd.Series(dtype="int64"),
        "amount": pd.Series(dtype="float64"),
    })

    result = save_rejected_records(
        rejected_df,
        output_directory=tmp_path,
        batch_name="batch_004",
    )

    output_file = tmp_path / "batch_004_rejected.csv"

    assert result["status"] == "SUCCESS"
    assert result["rejected_records"] == 0
    assert output_file.exists()


def test_uses_default_batch_name(tmp_path):
    rejected_df = pd.DataFrame({
        "transaction_id": [4001],
        "amount": [-75],
    })

    result = save_rejected_records(
        rejected_df,
        output_directory=tmp_path,
    )

    assert result["batch_name"] == "initial"
    assert (tmp_path / "initial_rejected.csv").exists()
