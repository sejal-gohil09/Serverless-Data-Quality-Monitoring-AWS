
import json
from pathlib import Path


class ReportSummary:
    """Summarise data-quality reports across multiple batches."""

    def __init__(
        self,
        report_directory: str | Path = "reports/data_quality",
    ):
        self.report_directory = Path(report_directory)

    def generate_summary(self) -> dict:
        """Read available JSON reports and calculate overall metrics."""

        report_files = sorted(
            self.report_directory.glob("*_quality_report.json")
        )

        reports = []

        for file_path in report_files:
            with file_path.open("r", encoding="utf-8") as file:
                reports.append(json.load(file))

        total_records = sum(
            report["summary"]["total_records"]
            for report in reports
        )
        valid_records = sum(
            report["summary"]["valid_records"]
            for report in reports
        )
        rejected_records = sum(
            report["summary"]["rejected_records"]
            for report in reports
        )

        return {
            "reports_found": len(reports),
            "batches": [
                report["batch_name"] for report in reports
            ],
            "total_records": total_records,
            "valid_records": valid_records,
            "rejected_records": rejected_records,
            "rejection_rate_percent": round(
                rejected_records / total_records * 100, 2
            ) if total_records else 0.0,
            "overall_status": (
                "PASSED" if rejected_records == 0 else "FAILED"
            ) if reports else "NO_REPORTS",
        }


if __name__ == "__main__":
    summary_generator = ReportSummary()
    summary = summary_generator.generate_summary()

    print("\nDATA QUALITY REPORT SUMMARY")
    print("-" * 45)

    for key, value in summary.items():
        print(f"{key}: {value}")
