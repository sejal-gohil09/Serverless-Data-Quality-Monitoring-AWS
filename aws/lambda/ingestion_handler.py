
import json
import logging
from pathlib import Path
from urllib.parse import unquote_plus

import boto3

from src.orchestration.event_processor import process_file_event

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def _process_local_file(file_path: str) -> dict:
    """Support local testing without an AWS S3 event."""
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {path}")

    return process_file_event(path)


def _process_s3_record(record: dict) -> dict:
    """Download an uploaded S3 CSV file and process it."""
    try:
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])
    except (KeyError, TypeError) as exc:
        raise ValueError("Invalid S3 event record.") from exc

    if not key.lower().endswith(".csv"):
        return {
            "status": "SKIPPED",
            "reason": "Only CSV files are supported.",
            "bucket": bucket,
            "key": key,
        }

    local_path = Path("/tmp") / Path(key).name

    s3_client = boto3.client("s3")
    s3_client.download_file(bucket, key, str(local_path))

    result = process_file_event(local_path)
    result["bucket"] = bucket
    result["s3_key"] = key

    return result


def lambda_handler(event: dict, context=None) -> dict:
    """Handle local test events or genuine S3 ObjectCreated events."""
    try:
        if event.get("file_path"):
            result = _process_local_file(event["file_path"])
            results = [result]

        elif event.get("Records"):
            results = [
                _process_s3_record(record)
                for record in event["Records"]
            ]

        else:
            raise ValueError(
                "Event must contain an S3 Records list or file_path."
            )

        failed = any(
            result.get("status") == "FAILED"
            for result in results
        )

        skipped = all(
            result.get("status") == "SKIPPED"
            for result in results
        )

        status = (
            "FAILED" if failed
            else "SKIPPED" if skipped
            else "SUCCESS"
        )

        response = {
            "status": status,
            "processed_files": len(results),
            "results": results,
        }

        logger.info("Ingestion result: %s", json.dumps(response))

        return {
            "statusCode": 200 if status != "FAILED" else 422,
            "body": json.dumps(response, default=str),
        }

    except (ValueError, FileNotFoundError) as exc:
        logger.warning("Invalid ingestion event: %s", exc)

        return {
            "statusCode": 400,
            "body": json.dumps({
                "status": "FAILED",
                "error": str(exc),
            }),
        }

    except Exception:
        logger.exception("Ingestion handler failed.")

        return {
            "statusCode": 500,
            "body": json.dumps({
                "status": "FAILED",
                "error": "An unexpected ingestion error occurred.",
            }),
        }
