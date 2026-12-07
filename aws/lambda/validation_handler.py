
import json
import logging
from pathlib import Path

from src.ingestion.file_loader import load_csv_file
from src.validation.duplicate_checks import check_duplicate_transactions
from src.validation.freshness_checks import check_data_freshness
from src.validation.invalid_value_checks import check_invalid_values
from src.validation.null_checks import check_null_values
from src.validation.schema_validation import validate_schema

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def lambda_handler(event: dict, context=None) -> dict:
    """Run data-quality validation on an incoming CSV file."""

    try:
        file_path = event.get("file_path")

        if not file_path:
            raise ValueError("Event must contain a 'file_path' value.")

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Input file not found: {path}")

        df = load_csv_file(path)

        schema_result = validate_schema(df)

        if schema_result["status"] != "PASSED":
            report = {
                "status": "FAILED",
                "file_name": path.name,
                "records_checked": len(df),
                "schema": schema_result,
                "error": "Schema validation failed.",
            }
        else:
            null_result = check_null_values(df)
            _duplicate_mask, duplicate_result = (
                check_duplicate_transactions(df)
            )
            invalid_result = check_invalid_values(df)
            freshness_result = check_data_freshness(df)

            report = {
                "status": "COMPLETED",
                "file_name": path.name,
                "records_checked": len(df),
                "schema": schema_result,
                "null_checks": null_result,
                "duplicate_checks": duplicate_result,
                "invalid_value_checks": invalid_result,
                "freshness_checks": freshness_result,
            }

        logger.info("Validation report: %s", json.dumps(report, default=str))

        return {
            "statusCode": 200,
            "body": json.dumps(report, default=str),
        }

    except Exception as exc:
        logger.exception("Validation handler failed.")

        return {
            "statusCode": 500,
            "body": json.dumps({
                "status": "FAILED",
                "error": str(exc),
            }),
        }
