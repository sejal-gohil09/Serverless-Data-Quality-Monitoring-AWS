
import json
from datetime import UTC, datetime
from pathlib import Path


class MetricsCollector:
    """Collect and persist local data pipeline metrics."""

    def __init__(
        self,
        output_directory: str | Path = "reports/execution_logs",
    ):
        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(parents=True, exist_ok=True)

        self.metrics_file = (
            self.output_directory / "pipeline_metrics.jsonl"
        )

    def collect_metrics(
        self,
        total_records: int,
        valid_records: int,
        rejected_records: int,
        processing_duration_seconds: float,
        quality_failures: int = 0,
    ) -> dict:
        """Create and save a pipeline metrics record."""

        if min(
            total_records,
            valid_records,
            rejected_records,
            quality_failures,
        ) < 0:
            raise ValueError("Record counts cannot be negative.")

        if processing_duration_seconds < 0:
            raise ValueError("Processing duration cannot be negative.")

        if valid_records + rejected_records != total_records:
            raise ValueError(
                "Valid and rejected records must equal total records."
            )

        metrics = {
            "timestamp": datetime.now(UTC).isoformat(),
            "total_records": total_records,
            "valid_records": valid_records,
            "rejected_records": rejected_records,
            "processing_duration_seconds": round(
                processing_duration_seconds, 4
            ),
            "quality_failures": quality_failures,
        }

        with self.metrics_file.open("a", encoding="utf-8") as file:
            file.write(json.dumps(metrics) + "\n")

        return metrics


if __name__ == "__main__":
    collector = MetricsCollector()

    result = collector.collect_metrics(
        total_records=1000,
        valid_records=920,
        rejected_records=80,
        processing_duration_seconds=2.45,
        quality_failures=3,
    )

    print("\nPIPELINE METRICS TEST")
    print("-" * 40)

    for metric, value in result.items():
        print(f"{metric}: {value}")

    print("Metrics file:", collector.metrics_file)
