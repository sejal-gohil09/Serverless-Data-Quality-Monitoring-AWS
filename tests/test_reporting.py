
import json

import pytest

from src.reporting.quality_report import QualityReportGenerator
from src.reporting.report_summary import ReportSummary


def test_generate_quality_report_successfully(tmp_path):
    generator = QualityReportGenerator(output_directory=tmp_path)

    result = generator.generate_report(
        batch_name="batch_001",
        total_records=1000,
        valid_records=950,
        rejected_records=50,
        validation_results={
            "null_checks": "PASSED",
            "duplicate_checks": "FAILED",
        },
    )

    report = result["report"]

    assert result["status"] == "SUCCESS"
    assert report["batch_name"] == "batch_001"
    assert report["summary"]["total_records"] == 1000
    assert report["summary"]["valid_records"] == 950
    assert report["summary"]["rejected_records"] == 50
    assert report["summary"]["rejection_rate_percent"] == 5.0
    assert report["overall_status"] == "FAILED"
    assert "report_generated_at" in report


def test_quality_report_is_saved_as_json(tmp_path):
    generator = QualityReportGenerator(output_directory=tmp_path)

    result = generator.generate_report(
        batch_name="batch_002",
        total_records=100,
        valid_records=100,
        rejected_records=0,
        validation_results={"schema_validation": "PASSED"},
    )

    assert result["status"] == "SUCCESS"
    output_file = tmp_path / "batch_002_quality_report.json"

    assert output_file.exists()

    with output_file.open(encoding="utf-8") as file:
        saved_report = json.load(file)

    assert saved_report["batch_name"] == "batch_002"
    assert saved_report["overall_status"] == "PASSED"
    assert saved_report["summary"]["rejection_rate_percent"] == 0.0


def test_report_with_rejected_records_has_failed_status(tmp_path):
    generator = QualityReportGenerator(output_directory=tmp_path)

    result = generator.generate_report(
        batch_name="batch_003",
        total_records=200,
        valid_records=180,
        rejected_records=20,
        validation_results={},
    )

    assert result["report"]["overall_status"] == "FAILED"


def test_report_with_zero_records(tmp_path):
    generator = QualityReportGenerator(output_directory=tmp_path)

    result = generator.generate_report(
        batch_name="empty_batch",
        total_records=0,
        valid_records=0,
        rejected_records=0,
        validation_results={},
    )

    assert result["report"]["summary"]["rejection_rate_percent"] == 0.0
    assert result["report"]["overall_status"] == "PASSED"


def test_negative_record_counts_raise_error(tmp_path):
    generator = QualityReportGenerator(output_directory=tmp_path)

    with pytest.raises(
        ValueError,
        match="Record counts cannot be negative",
    ):
        generator.generate_report(
            batch_name="invalid_batch",
            total_records=100,
            valid_records=90,
            rejected_records=-10,
            validation_results={},
        )


def test_inconsistent_record_counts_raise_error(tmp_path):
    generator = QualityReportGenerator(output_directory=tmp_path)

    with pytest.raises(
        ValueError,
        match="Valid and rejected records must equal total records",
    ):
        generator.generate_report(
            batch_name="invalid_batch",
            total_records=100,
            valid_records=80,
            rejected_records=10,
            validation_results={},
        )
def create_sample_report(directory, batch_name, total, valid, rejected):
    directory.mkdir(parents=True, exist_ok=True)

    report = {
        "batch_name": batch_name,
        "summary": {
            "total_records": total,
            "valid_records": valid,
            "rejected_records": rejected,
        },
    }

    file_path = directory / f"{batch_name}_quality_report.json"

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(report, file)


def test_summary_combines_multiple_batch_reports(tmp_path):
    create_sample_report(tmp_path, "batch_001", 1000, 950, 50)
    create_sample_report(tmp_path, "batch_002", 2000, 1900, 100)

    summary = ReportSummary(tmp_path).generate_summary()

    assert summary["reports_found"] == 2
    assert summary["total_records"] == 3000
    assert summary["valid_records"] == 2850
    assert summary["rejected_records"] == 150
    assert summary["rejection_rate_percent"] == 5.0
    assert summary["overall_status"] == "FAILED"


def test_summary_lists_batch_names(tmp_path):
    create_sample_report(tmp_path, "batch_001", 100, 100, 0)
    create_sample_report(tmp_path, "batch_002", 200, 200, 0)

    summary = ReportSummary(tmp_path).generate_summary()

    assert summary["batches"] == ["batch_001", "batch_002"]


def test_summary_returns_passed_when_no_records_rejected(tmp_path):
    create_sample_report(tmp_path, "batch_001", 100, 100, 0)

    summary = ReportSummary(tmp_path).generate_summary()

    assert summary["overall_status"] == "PASSED"
    assert summary["rejection_rate_percent"] == 0.0


def test_summary_returns_no_reports_when_directory_is_empty(tmp_path):
    summary = ReportSummary(tmp_path).generate_summary()

    assert summary["reports_found"] == 0
    assert summary["batches"] == []
    assert summary["total_records"] == 0
    assert summary["valid_records"] == 0
    assert summary["rejected_records"] == 0
    assert summary["rejection_rate_percent"] == 0.0
    assert summary["overall_status"] == "NO_REPORTS"


def test_summary_ignores_unrelated_json_files(tmp_path):
    create_sample_report(tmp_path, "batch_001", 100, 90, 10)

    unrelated_file = tmp_path / "other_data.json"
    unrelated_file.write_text(
        json.dumps({"example": "not a quality report"}),
        encoding="utf-8",
    )

    summary = ReportSummary(tmp_path).generate_summary()

    assert summary["reports_found"] == 1
    assert summary["total_records"] == 100
