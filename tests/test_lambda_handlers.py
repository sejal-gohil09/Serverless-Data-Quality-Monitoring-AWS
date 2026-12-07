
import importlib.util
import json
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_lambda_handler(filename, module_name):
    """Load a Lambda handler from the aws/lambda directory."""
    handler_path = PROJECT_ROOT / "aws" / "lambda" / filename

    spec = importlib.util.spec_from_file_location(
        module_name,
        handler_path,
    )

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module.lambda_handler


@pytest.fixture
def ingestion_handler():
    return load_lambda_handler(
        "ingestion_handler.py",
        "ingestion_handler",
    )

def test_ingestion_handler_rejects_missing_event(ingestion_handler):
    result = ingestion_handler({})

    assert result["statusCode"] == 400

    body = json.loads(result["body"])

    assert body["status"] == "FAILED"
    assert "file_path" in body["error"] or "S3 Records" in body["error"]


def test_ingestion_handler_rejects_nonexistent_file(ingestion_handler):
    result = ingestion_handler({
        "file_path": "missing_file.csv",
    })

    assert result["statusCode"] == 400

    body = json.loads(result["body"])

    assert body["status"] == "FAILED"
    assert "Input file not found" in body["error"]


def test_ingestion_handler_returns_success_for_valid_file(
    ingestion_handler,
    tmp_path,
    monkeypatch,
):
    input_file = tmp_path / "transactions.csv"
    input_file.write_text(
        "transaction_id\n1001\n",
        encoding="utf-8",
    )

    expected_result = {
        "event": "file_received",
        "file_name": "transactions.csv",
        "status": "SUCCESS",
        "records_received": 1,
        "schema_status": "PASSED",
        "error": None,
    }

    monkeypatch.setitem(
        ingestion_handler.__globals__,
        "process_file_event",
        lambda path: expected_result,
    )

    result = ingestion_handler({
        "file_path": str(input_file),
    })

    assert result["statusCode"] == 200

    body = json.loads(result["body"])

    assert body["status"] == "SUCCESS"
    assert body["processed_files"] == 1
    assert body["results"][0]["file_name"] == "transactions.csv"


def test_ingestion_handler_returns_failure_when_processing_fails(
    ingestion_handler,
    tmp_path,
    monkeypatch,
):
    input_file = tmp_path / "invalid.csv"
    input_file.write_text("transaction_id\n1001\n", encoding="utf-8")

    monkeypatch.setitem(
        ingestion_handler.__globals__,
        "process_file_event",
        lambda path: {
            "event": "file_received",
            "file_name": "invalid.csv",
            "status": "FAILED",
            "records_received": 1,
            "schema_status": "FAILED",
            "error": "Invalid schema",
        },
    )

    result = ingestion_handler({
        "file_path": str(input_file),
    })

    assert result["statusCode"] == 422

    body = json.loads(result["body"])

    assert body["status"] == "FAILED"


def test_ingestion_handler_processes_s3_upload_event(
    ingestion_handler,
    tmp_path,
    monkeypatch,
):
    class MockS3Client:
        def download_file(self, bucket, key, filename):
            Path(filename).write_text(
                "transaction_id\n1001\n",
                encoding="utf-8",
            )

    original_path = Path

    def patched_path(value):
        if str(value) == "/tmp":
            return tmp_path
        return original_path(value)

    monkeypatch.setitem(
        ingestion_handler.__globals__,
        "Path",
        patched_path,
    )

    monkeypatch.setattr(
        ingestion_handler.__globals__["boto3"],
        "client",
        lambda service: MockS3Client(),
    )

    monkeypatch.setitem(
        ingestion_handler.__globals__,
        "process_file_event",
        lambda path: {
            "event": "file_received",
            "file_name": "transactions.csv",
            "status": "SUCCESS",
            "records_received": 1,
            "schema_status": "PASSED",
            "error": None,
        },
    )

    result = ingestion_handler({
        "Records": [
            {
                "s3": {
                    "bucket": {"name": "test-data-bucket"},
                    "object": {"key": "incoming/transactions.csv"},
                }
            }
        ]
    })

    assert result["statusCode"] == 200

    body = json.loads(result["body"])

    assert body["status"] == "SUCCESS"
    assert body["processed_files"] == 1
    assert body["results"][0]["bucket"] == "test-data-bucket"
    assert body["results"][0]["s3_key"] == "incoming/transactions.csv"


def test_ingestion_handler_skips_non_csv_s3_object(
    ingestion_handler,
):
    result = ingestion_handler({
        "Records": [
            {
                "s3": {
                    "bucket": {"name": "test-data-bucket"},
                    "object": {"key": "incoming/readme.txt"},
                }
            }
        ]
    })

    assert result["statusCode"] == 200

    body = json.loads(result["body"])

    assert body["status"] == "SKIPPED"
    assert body["results"][0]["reason"] == "Only CSV files are supported."


@pytest.fixture
def validation_handler():
    return load_lambda_handler(
        "validation_handler.py",
        "validation_handler",
    )


def test_validation_handler_rejects_missing_file_path(validation_handler):
    result = validation_handler({})

    assert result["statusCode"] == 500

    body = json.loads(result["body"])

    assert body["status"] == "FAILED"
    assert "file_path" in body["error"]


def test_validation_handler_rejects_nonexistent_file(validation_handler):
    result = validation_handler({
        "file_path": "missing_transactions.csv",
    })

    assert result["statusCode"] == 500

    body = json.loads(result["body"])

    assert body["status"] == "FAILED"
    assert "Input file not found" in body["error"]


def test_validation_handler_processes_valid_schema(
    validation_handler,
    tmp_path,
):
    input_file = tmp_path / "valid_transactions.csv"

    input_file.write_text(
        "transaction_id,transaction_date,customer_id,account_type,"
        "transaction_type,amount,currency,merchant,transaction_status\n"
        "1001,12/01/2026,501,Savings,Credit,250,USD,Amazon,Completed\n",
        encoding="utf-8",
    )

    result = validation_handler({
        "file_path": str(input_file),
    })

    assert result["statusCode"] == 200

    body = json.loads(result["body"])

    assert body["status"] == "COMPLETED"
    assert body["records_checked"] == 1
    assert body["schema"]["status"] == "PASSED"
    assert "null_checks" in body
    assert "duplicate_checks" in body
    assert "invalid_value_checks" in body
    assert "freshness_checks" in body


def test_validation_handler_reports_invalid_schema(
    validation_handler,
    tmp_path,
):
    input_file = tmp_path / "invalid_schema.csv"
    input_file.write_text(
        "transaction_id,amount\n1001,250\n",
        encoding="utf-8",
    )

    result = validation_handler({
        "file_path": str(input_file),
    })

    assert result["statusCode"] == 200

    body = json.loads(result["body"])

    assert body["status"] == "FAILED"
    assert body["schema"]["status"] == "FAILED"
    assert body["error"] == "Schema validation failed."


@pytest.fixture
def alert_handler():
    return load_lambda_handler(
        "alert_handler.py",
        "alert_handler",
    )


def test_alert_handler_rejects_missing_required_fields(alert_handler):
    result = alert_handler({})

    assert result["statusCode"] == 500

    body = json.loads(result["body"])

    assert body["status"] == "FAILED"
    assert "total_records" in body["error"]


def test_alert_handler_generates_warning_for_high_rejection_rate(
    alert_handler,
    tmp_path,
    monkeypatch,
):
    from src.monitoring.alert_manager import AlertManager

    monkeypatch.setitem(
        alert_handler.__globals__,
        "AlertManager",
        lambda failure_threshold=5.0: AlertManager(
            output_directory=tmp_path,
            failure_threshold=failure_threshold,
        ),
    )

    result = alert_handler({
        "total_records": 1000,
        "rejected_records": 120,
        "pipeline_status": "SUCCESS",
        "failure_threshold": 5.0,
    })

    assert result["statusCode"] == 200

    body = json.loads(result["body"])

    assert body["status"] == "COMPLETED"
    assert body["alerts_generated"] == 1
    assert body["alerts"][0]["severity"] == "WARNING"
    assert body["alerts"][0]["alert_type"] == "HIGH_REJECTION_RATE"


def test_alert_handler_returns_no_alert_for_low_rejection_rate(
    alert_handler,
    tmp_path,
    monkeypatch,
):
    from src.monitoring.alert_manager import AlertManager

    monkeypatch.setitem(
        alert_handler.__globals__,
        "AlertManager",
        lambda failure_threshold=5.0: AlertManager(
            output_directory=tmp_path,
            failure_threshold=failure_threshold,
        ),
    )

    result = alert_handler({
        "total_records": 1000,
        "rejected_records": 10,
        "pipeline_status": "SUCCESS",
        "failure_threshold": 5.0,
    })

    assert result["statusCode"] == 200

    body = json.loads(result["body"])

    assert body["status"] == "COMPLETED"
    assert body["alerts_generated"] == 0
    assert body["alerts"] == []


def test_alert_handler_generates_critical_alert_for_pipeline_failure(
    alert_handler,
    tmp_path,
    monkeypatch,
):
    from src.monitoring.alert_manager import AlertManager

    monkeypatch.setitem(
        alert_handler.__globals__,
        "AlertManager",
        lambda failure_threshold=5.0: AlertManager(
            output_directory=tmp_path,
            failure_threshold=failure_threshold,
        ),
    )

    result = alert_handler({
        "total_records": 1000,
        "rejected_records": 0,
        "pipeline_status": "FAILED",
        "failure_threshold": 5.0,
    })

    assert result["statusCode"] == 200

    body = json.loads(result["body"])

    assert body["status"] == "COMPLETED"
    assert body["alerts_generated"] >= 1
    assert any(
        alert["severity"] == "CRITICAL"
        for alert in body["alerts"]
    )
