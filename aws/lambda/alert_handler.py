
import json
import logging

from src.monitoring.alert_manager import AlertManager

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def lambda_handler(event: dict, context=None) -> dict:
    """Evaluate pipeline results and generate quality alerts."""

    try:
        total_records = event.get("total_records")
        rejected_records = event.get("rejected_records")
        pipeline_status = event.get("pipeline_status", "SUCCESS")
        failure_threshold = event.get("failure_threshold", 5.0)

        if total_records is None or rejected_records is None:
            raise ValueError(
                "Event must contain total_records and rejected_records."
            )

        alert_manager = AlertManager(
            failure_threshold=failure_threshold
        )

        alerts = alert_manager.evaluate(
            total_records=total_records,
            rejected_records=rejected_records,
            pipeline_status=pipeline_status,
        )

        result = {
            "status": "COMPLETED",
            "total_records": total_records,
            "rejected_records": rejected_records,
            "alerts_generated": len(alerts),
            "alerts": alerts,
        }

        logger.info("Alert evaluation: %s", json.dumps(result, default=str))

        return {
            "statusCode": 200,
            "body": json.dumps(result, default=str),
        }

    except Exception as exc:
        logger.exception("Alert handler failed.")

        return {
            "statusCode": 500,
            "body": json.dumps({
                "status": "FAILED",
                "error": str(exc),
            }),
        }
