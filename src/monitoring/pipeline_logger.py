
import json
import logging
from datetime import UTC, datetime
from pathlib import Path


class PipelineLogger:
    """Write structured JSON events to a local pipeline log."""

    def __init__(
        self,
        log_directory: str | Path = "reports/execution_logs",
        log_file: str = "pipeline_events.jsonl",
    ):
        self.log_directory = Path(log_directory)
        self.log_directory.mkdir(parents=True, exist_ok=True)

        self.log_path = self.log_directory / log_file

        self.logger = logging.getLogger("data_quality_pipeline")
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            handler = logging.FileHandler(
                self.log_path,
                encoding="utf-8",
            )
            handler.setFormatter(logging.Formatter("%(message)s"))
            self.logger.addHandler(handler)

    def log_event(
        self,
        event_name: str,
        status: str,
        details: dict | None = None,
    ) -> dict:
        """Record one structured pipeline event."""

        event = {
            "timestamp": datetime.now(UTC).isoformat(),
            "event": event_name,
            "status": status,
            "details": details or {},
        }

        self.logger.info(
            json.dumps(event, default=str)
        )

        return event


if __name__ == "__main__":
    pipeline_logger = PipelineLogger()

    event = pipeline_logger.log_event(
        event_name="pipeline_test",
        status="SUCCESS",
        details={
            "message": "Structured logging test completed",
            "environment": "local",
        },
    )

    print("\nPIPELINE LOGGER TEST")
    print("-" * 40)
    print("Event:", event["event"])
    print("Status:", event["status"])
    print("Log file:", pipeline_logger.log_path)
