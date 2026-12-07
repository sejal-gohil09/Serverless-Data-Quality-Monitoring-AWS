
import json
import logging

import pytest

from src.monitoring.alert_manager import AlertManager
from src.monitoring.metrics_collector import MetricsCollector
from src.monitoring.pipeline_logger import PipelineLogger


@pytest.fixture
def clean_pipeline_logger():
    logger = logging.getLogger("data_quality_pipeline")

    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)

    yield

    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)


def test_collect_metrics_returns_expected_values(tmp_path):
    collector = MetricsCollector(output_directory=tmp_path)

    result = collector.collect_metrics(
        total_records=1000,
        valid_records=920,
        rejected_records=80,
        processing_duration_seconds=2.45678,
        quality_failures=3,
    )

    assert result["total_records"] == 1000
    assert result["valid_records"] == 920
    assert result["rejected_records"] == 80
    assert result["processing_duration_seconds"] == 2.4568
    assert result["quality_failures"] == 3
    assert "timestamp" in result


def test_metrics_are_saved_as_jsonl(tmp_path):
    collector = MetricsCollector(output_directory=tmp_path)

    collector.collect_metrics(
        total_records=100,
        valid_records=90,
        rejected_records=10,
        processing_duration_seconds=1.5,
    )

    assert collector.metrics_file.exists()

    with collector.metrics_file.open(encoding="utf-8") as file:
        saved_metrics = json.loads(file.readline())

    assert saved_metrics["total_records"] == 100
    assert saved_metrics["valid_records"] == 90
    assert saved_metrics["rejected_records"] == 10


def test_multiple_metrics_are_appended(tmp_path):
    collector = MetricsCollector(output_directory=tmp_path)

    for _ in range(2):
        collector.collect_metrics(
            total_records=10,
            valid_records=8,
            rejected_records=2,
            processing_duration_seconds=0.5,
        )

    with collector.metrics_file.open(encoding="utf-8") as file:
        records = [json.loads(line) for line in file]

    assert len(records) == 2


def test_negative_record_counts_raise_error(tmp_path):
    collector = MetricsCollector(output_directory=tmp_path)

    with pytest.raises(ValueError, match="Record counts cannot be negative"):
        collector.collect_metrics(
            total_records=10,
            valid_records=8,
            rejected_records=2,
            processing_duration_seconds=1.0,
            quality_failures=-1,
        )


def test_negative_processing_duration_raises_error(tmp_path):
    collector = MetricsCollector(output_directory=tmp_path)

    with pytest.raises(
        ValueError,
        match="Processing duration cannot be negative",
    ):
        collector.collect_metrics(
            total_records=10,
            valid_records=8,
            rejected_records=2,
            processing_duration_seconds=-1.0,
        )


def test_inconsistent_record_counts_raise_error(tmp_path):
    collector = MetricsCollector(output_directory=tmp_path)

    with pytest.raises(
        ValueError,
        match="Valid and rejected records must equal total records",
    ):
        collector.collect_metrics(
            total_records=100,
            valid_records=80,
            rejected_records=10,
            processing_duration_seconds=1.0,
        )
def test_high_rejection_rate_generates_warning(tmp_path):
    manager = AlertManager(
        output_directory=tmp_path,
        failure_threshold=5.0,
    )

    alerts = manager.evaluate(
        total_records=1000,
        rejected_records=80,
        pipeline_status="SUCCESS",
    )

    assert len(alerts) == 1
    assert alerts[0]["alert_type"] == "HIGH_REJECTION_RATE"
    assert alerts[0]["severity"] == "WARNING"

def test_pipeline_failure_generates_critical_alert(tmp_path):
    manager = AlertManager(output_directory=tmp_path)

    alerts = manager.evaluate(
        total_records=100,
        rejected_records=0,
        pipeline_status="FAILED",
    )

    assert len(alerts) == 1
    assert alerts[0]["alert_type"] == "PIPELINE_FAILURE"
    assert alerts[0]["severity"] == "CRITICAL"


def test_no_alert_when_pipeline_is_healthy(tmp_path):
    manager = AlertManager(
        output_directory=tmp_path,
        failure_threshold=5.0,
    )

    alerts = manager.evaluate(
        total_records=1000,
        rejected_records=20,
        pipeline_status="SUCCESS",
    )

    assert alerts == []


def test_alerts_are_saved_as_jsonl(tmp_path):
    manager = AlertManager(output_directory=tmp_path)

    alerts = manager.evaluate(
        total_records=100,
        rejected_records=10,
        pipeline_status="FAILED",
    )

    assert manager.alert_file.exists()

    with manager.alert_file.open(encoding="utf-8") as file:
        saved_alerts = [
            json.loads(line) for line in file
        ]

    assert len(saved_alerts) == len(alerts)
    assert saved_alerts[0]["alert_type"] == "PIPELINE_FAILURE"


def test_invalid_failure_threshold_raises_error(tmp_path):
    with pytest.raises(
        ValueError,
        match="Failure threshold must be between 0 and 100",
    ):
        AlertManager(
            output_directory=tmp_path,
            failure_threshold=105,
        )


def test_rejected_records_cannot_exceed_total(tmp_path):
    manager = AlertManager(output_directory=tmp_path)

    with pytest.raises(
        ValueError,
        match="Rejected records cannot exceed total records",
    ):
        manager.evaluate(
            total_records=100,
            rejected_records=120,
        )


def test_pipeline_logger_creates_log_directory(tmp_path, clean_pipeline_logger):
    

    log_directory = tmp_path / "custom_logs"

    logger = PipelineLogger(log_directory=log_directory)

    assert log_directory.exists()
    assert logger.log_path.exists()
    assert logger.log_path.name == "pipeline_events.jsonl"


def test_pipeline_logger_writes_structured_event(tmp_path, clean_pipeline_logger):

    logger = PipelineLogger(log_directory=tmp_path)

    event = logger.log_event(
        event_name="ingestion_started",
        status="SUCCESS",
        details={"records": 100},
    )

    saved_event = json.loads(logger.log_path.read_text(encoding="utf-8"))

    assert saved_event["event"] == "ingestion_started"
    assert saved_event["status"] == "SUCCESS"
    assert saved_event["details"] == {"records": 100}
    assert event["event"] == "ingestion_started"


def test_pipeline_logger_generates_utc_timestamp(tmp_path, clean_pipeline_logger):

    logger = PipelineLogger(log_directory=tmp_path)

    event = logger.log_event("pipeline_test", "SUCCESS")

    from datetime import datetime

    timestamp = datetime.fromisoformat(event["timestamp"])

    assert timestamp.tzinfo is not None
    assert timestamp.utcoffset().total_seconds() == 0


def test_pipeline_logger_uses_empty_details_by_default(tmp_path, clean_pipeline_logger):

    logger = PipelineLogger(log_directory=tmp_path)

    event = logger.log_event(
        event_name="validation_completed",
        status="SUCCESS",
    )

    assert event["details"] == {}

    saved_event = json.loads(logger.log_path.read_text(encoding="utf-8"))

    assert saved_event["details"] == {}


def test_pipeline_logger_appends_multiple_events(tmp_path, clean_pipeline_logger):

    logger = PipelineLogger(log_directory=tmp_path)

    logger.log_event("ingestion", "SUCCESS")
    logger.log_event("validation", "SUCCESS")
    logger.log_event("reporting", "SUCCESS")

    lines = logger.log_path.read_text(encoding="utf-8").splitlines()

    assert len(lines) == 3

    events = [json.loads(line) for line in lines]

    assert [event["event"] for event in events] == [
        "ingestion",
        "validation",
        "reporting",
    ]

def test_pipeline_logger_does_not_add_duplicate_handlers(
    tmp_path,
    clean_pipeline_logger,
):
    first_logger = PipelineLogger(log_directory=tmp_path)
    second_logger = PipelineLogger(log_directory=tmp_path)

    assert first_logger.logger is second_logger.logger
    assert len(first_logger.logger.handlers) == 1