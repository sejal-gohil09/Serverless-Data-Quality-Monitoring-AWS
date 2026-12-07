
import json
from datetime import UTC, datetime
from pathlib import Path


class AlertManager:
    """Generate and store local data-quality alerts."""

    def __init__(
        self,
        output_directory: str | Path = "reports/execution_logs",
        failure_threshold: float = 5.0,
    ):
        if not 0 <= failure_threshold <= 100:
            raise ValueError(
                "Failure threshold must be between 0 and 100."
            )

        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(parents=True, exist_ok=True)

        self.alert_file = self.output_directory / "pipeline_alerts.jsonl"
        self.failure_threshold = failure_threshold

    def evaluate(
        self,
        total_records: int,
        rejected_records: int,
        pipeline_status: str = "SUCCESS",
    ) -> list[dict]:
        """Evaluate pipeline results and generate alerts."""

        if total_records < 0 or rejected_records < 0:
            raise ValueError("Record counts cannot be negative.")

        if rejected_records > total_records:
            raise ValueError(
                "Rejected records cannot exceed total records."
            )

        alerts = []

        if pipeline_status.upper() != "SUCCESS":
            alerts.append(
                self._create_alert(
                    "PIPELINE_FAILURE",
                    "CRITICAL",
                    f"Pipeline finished with status: {pipeline_status}",
                )
            )

        rejection_rate = (
            (rejected_records / total_records) * 100
            if total_records > 0
            else 0.0
        )

        if rejection_rate > self.failure_threshold:
            alerts.append(
                self._create_alert(
                    "HIGH_REJECTION_RATE",
                    "WARNING",
                    (
                        f"Rejected {rejection_rate:.2f}% of records. "
                        f"Threshold: {self.failure_threshold:.2f}%."
                    ),
                )
            )

        if alerts:
            with self.alert_file.open("a", encoding="utf-8") as file:
                for alert in alerts:
                    file.write(json.dumps(alert) + "\n")

        return alerts

    @staticmethod
    def _create_alert(
        alert_type: str,
        severity: str,
        message: str,
    ) -> dict:
        return {
            "timestamp": datetime.now(UTC).isoformat(),
            "alert_type": alert_type,
            "severity": severity,
            "message": message,
        }


if __name__ == "__main__":
    manager = AlertManager(failure_threshold=5.0)

    generated_alerts = manager.evaluate(
        total_records=1000,
        rejected_records=80,
        pipeline_status="SUCCESS",
    )

    print("\nALERT MANAGER TEST")
    print("-" * 40)
    print("Alerts generated:", len(generated_alerts))

    for alert in generated_alerts:
        print(alert["severity"], "-", alert["alert_type"])
        print(alert["message"])

    print("Alert file:", manager.alert_file)
