
import json
from datetime import UTC, datetime
from pathlib import Path


class QualityReportGenerator:
    """Generate and save data-quality reports."""

    def __init__(
        self,
        output_directory: str | Path = "reports/data_quality",
    ):
        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(parents=True, exist_ok=True)

    def generate_report(
        self,
        batch_name: str,
        total_records: int,
        valid_records: int,
        rejected_records: int,
        validation_results: dict,
    ) -> dict:
        """Create a quality report for one batch."""

        if min(total_records, valid_records, rejected_records) < 0:
            raise ValueError("Record counts cannot be negative.")

        if valid_records + rejected_records != total_records:
            raise ValueError(
                "Valid and rejected records must equal total records."
            )

        report = {
            "report_generated_at": datetime.now(UTC).isoformat(),
            "batch_name": batch_name,
            "summary": {
                "total_records": total_records,
                "valid_records": valid_records,
                "rejected_records": rejected_records,
                "rejection_rate_percent": round(
                    rejected_records / total_records * 100, 2
                ) if total_records else 0.0,
            },
            "overall_status": (
                "PASSED" if rejected_records == 0 else "FAILED"
            ),
            "validation_results": validation_results,
        }

        output_file = (
            self.output_directory / f"{batch_name}_quality_report.json"
        )

        with output_file.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4, default=str)

        return {
            "status": "SUCCESS",
            "report": report,
            "output_file": str(output_file),
        }


if __name__ == "__main__":
    generator = QualityReportGenerator()

    result = generator.generate_report(
        batch_name="test_batch_001",
        total_records=1000,
        valid_records=920,
        rejected_records=80,
        validation_results={
            "null_checks": "FAILED",
            "duplicate_checks": "PASSED",
            "schema_validation": "PASSED",
        },
    )

    print("\nQUALITY REPORT TEST")
    print("-" * 40)
    print("Report generation:", result["status"])
    print("Overall status:", result["report"]["overall_status"])
    print("Output file:", result["output_file"])
