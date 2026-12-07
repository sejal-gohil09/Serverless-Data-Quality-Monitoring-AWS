
import pandas as pd
import pytest

from src.orchestration import pipeline_orchestrator as orchestrator


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame(
        {
            "transaction_id": [1001, 1002, 1003],
            "transaction_date": [
                "12/01/2026",
                "12/01/2026",
                "12/01/2026",
            ],
            "customer_id": [101, 102, 103],
            "account_type": ["Savings", "Checking", "Current"],
            "transaction_type": ["Credit", "Debit", "Credit"],
            "amount": [100.0, 200.0, 300.0],
            "currency": ["USD", "USD", "USD"],
            "merchant": ["Shop A", "Shop B", "Shop C"],
            "transaction_status": [
                "Completed",
                "Pending",
                "Completed",
            ],
        }
    )


@pytest.fixture
def mock_pipeline_dependencies(monkeypatch, tmp_path):
    """Replace external pipeline dependencies with predictable test doubles."""

    monkeypatch.setattr(
        orchestrator,
        "PROCESSED_DIRECTORY",
        tmp_path / "processed",
    )

    monkeypatch.setattr(
        orchestrator,
        "load_yaml",
        lambda path: {
            "quality_framework": {
                "rules": {
                    "required_fields": {
                        "columns": [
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
                    },
                    "duplicate_transactions": {
                        "enabled": True,
                        "unique_key": ["transaction_id"],
                        "check_within_batch": True,
                        "check_across_batches": True,
                        "duplicate_policy": "quarantine_all_occurrences",
                    },
                    "exact_duplicates": {
                        "enabled": True,
                        "comparison_columns": "all",
                        "duplicate_policy": "keep_first_quarantine_rest",
                    },
                    "account_type": {
                        "enabled": True,
                        "allowed_values": [
                            "Savings",
                            "Checking",
                            "Current",
                        ],
                    },
                    "transaction_type": {
                        "enabled": True,
                        "allowed_values": ["Credit", "Debit"],
                    },
                    "transaction_status": {
                        "enabled": True,
                        "allowed_values": [
                            "Completed",
                            "Pending",
                            "Failed",
                        ],
                    },
                    "currency": {
                        "enabled": True,
                        "allowed_values": ["USD"],
                    },
                    "transaction_amount": {
                        "enabled": True,
                        "column": "amount",
                    },
                }
            }
        },
    )

    monkeypatch.setattr(
        orchestrator,
        "validate_schema",
        lambda df: {"status": "PASSED"},
    )

    monkeypatch.setattr(
        orchestrator,
        "check_null_values",
        lambda df, required_columns=None: {"status": "PASSED"},
    )

    monkeypatch.setattr(
        orchestrator,
        "check_duplicate_transactions",
        lambda df: (
            pd.Series(False, index=df.index),
            {"status": "PASSED", "duplicate_count": 0},
        ),
    )

    monkeypatch.setattr(
        orchestrator,
        "check_invalid_values",
        lambda df: {"status": "PASSED"},
    )

    monkeypatch.setattr(
        orchestrator,
        "check_data_freshness",
        lambda df, **kwargs : {"status": "PASSED"},
    )

    monkeypatch.setattr(
        orchestrator,
        "save_rejected_records",
        lambda rejected_df, batch_name: {
            "status": "SUCCESS",
            "record_count": len(rejected_df),
        },
    )

    class FakeQualityReportGenerator:
        def generate_report(self, **kwargs):
            return {"status": "SUCCESS", **kwargs}

    class FakeMetricsCollector:
        def collect_metrics(self, **kwargs):
            return {"status": "SUCCESS", **kwargs}

    class FakeAlertManager:
        def evaluate(self, **kwargs):
            return []

    monkeypatch.setattr(
        orchestrator,
        "QualityReportGenerator",
        FakeQualityReportGenerator,
    )

    monkeypatch.setattr(
        orchestrator,
        "MetricsCollector",
        FakeMetricsCollector,
    )

    monkeypatch.setattr(
        orchestrator,
        "AlertManager",
        FakeAlertManager,
    )

    monkeypatch.setattr(
        orchestrator,
        "record_processed_batch",
        lambda path, batch_name: {
            "status": "SUCCESS",
            "batch_name": batch_name,
        },
    )


def test_pipeline_processes_valid_initial_file(
    monkeypatch,
    sample_dataframe,
    mock_pipeline_dependencies,
    tmp_path,
):
    input_file = tmp_path / "initial.csv"

    monkeypatch.setattr(
        orchestrator,
        "load_csv_file",
        lambda path: sample_dataframe,
    )

    result = orchestrator.run_pipeline(
        file_path=input_file,
        batch_name="initial",
        incremental=False,
    )

    assert result["status"] == "SUCCESS"
    assert result["records_received"] == 3
    assert result["valid_records"] == 3
    assert result["rejected_records"] == 0


def test_pipeline_skips_already_processed_batch(
    monkeypatch,
    tmp_path,
):
    monkeypatch.setattr(
        orchestrator,
        "load_incremental_batch",
        lambda **kwargs: (
            pd.DataFrame(),
            {
                "status": "SKIPPED",
                "reason": "Batch content was already processed.",
                "row_count": 0,
            },
        ),
    )

    result = orchestrator.run_pipeline(
        file_path=tmp_path / "batch.csv",
        batch_name="batch_001",
        incremental=True,
    )

    assert result["status"] == "SKIPPED"
    assert result["records_received"] == 0


def test_pipeline_rejects_records_with_duplicate_ids(
    monkeypatch,
    sample_dataframe,
    mock_pipeline_dependencies,
    tmp_path,
):
    duplicate_mask = pd.Series(
        [False, True, True],
        index=sample_dataframe.index,
    )

    monkeypatch.setattr(
        orchestrator,
        "check_duplicate_transactions",
        lambda df: (
            duplicate_mask,
            {"status": "FAILED", "duplicate_count": 2},
        ),
    )

    monkeypatch.setattr(
        orchestrator,
        "load_csv_file",
        lambda path: sample_dataframe,
    )

    result = orchestrator.run_pipeline(
        file_path=tmp_path / "initial.csv",
        batch_name="duplicate_test",
        incremental=False,
    )

    assert result["status"] == "SUCCESS"
    assert result["valid_records"] == 1
    assert result["rejected_records"] == 2


def test_pipeline_rejects_all_records_when_schema_fails(
    monkeypatch,
    sample_dataframe,
    mock_pipeline_dependencies,
    tmp_path,
):
    monkeypatch.setattr(
        orchestrator,
        "validate_schema",
        lambda df: {"status": "FAILED"},
    )

    monkeypatch.setattr(
        orchestrator,
        "load_csv_file",
        lambda path: sample_dataframe,
    )

    result = orchestrator.run_pipeline(
        file_path=tmp_path / "initial.csv",
        batch_name="schema_failure",
        incremental=False,
    )

    assert result["status"] == "SUCCESS"
    assert result["valid_records"] == 0
    assert result["rejected_records"] == 3


def test_pipeline_returns_failure_when_loading_fails(
    monkeypatch,
    tmp_path,
):
    def raise_file_error(path):
        raise FileNotFoundError("Test input file not found.")

    monkeypatch.setattr(
        orchestrator,
        "load_csv_file",
        raise_file_error,
    )

    result = orchestrator.run_pipeline(
        file_path=tmp_path / "missing.csv",
        batch_name="missing_test",
        incremental=False,
    )

    assert result["status"] == "FAILED"
    assert "Test input file not found." in result["reason"]


def test_incremental_batch_is_recorded_after_success(
    monkeypatch,
    sample_dataframe,
    mock_pipeline_dependencies,
    tmp_path,
):
    recorded = []

    monkeypatch.setattr(
        orchestrator,
        "load_incremental_batch",
        lambda **kwargs: (
            sample_dataframe,
            {"status": "LOADED", "row_count": 3},
        ),
    )

    monkeypatch.setattr(
        orchestrator,
        "record_processed_batch",
        lambda path, batch_name: recorded.append(batch_name),
    )

    result = orchestrator.run_pipeline(
        file_path=tmp_path / "batch.csv",
        batch_name="batch_001",
        incremental=True,
    )

    assert result["status"] == "SUCCESS"
    assert recorded == ["batch_001"]
