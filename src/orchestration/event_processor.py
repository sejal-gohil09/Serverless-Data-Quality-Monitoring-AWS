
from pathlib import Path

import pandas as pd

from src.ingestion.file_loader import load_csv_file
from src.validation.schema_validation import validate_schema


def process_file_event(file_path: str | Path) -> dict:
    """Process a newly received CSV file event."""

    path = Path(file_path)

    result = {
        "event": "file_received",
        "file_name": path.name,
        "status": "FAILED",
        "records_received": 0,
        "schema_status": "NOT_CHECKED",
        "error": None,
    }

    try:
        # Step 1: Load the incoming CSV file.
        df = load_csv_file(path)
        result["records_received"] = len(df)

        # Step 2: Validate the incoming schema.
        schema_report = validate_schema(df)
        result["schema_status"] = schema_report["status"]

        if schema_report["status"] != "PASSED":
            result["error"] = "Incoming file failed schema validation."
            return result

        result["status"] = "SUCCESS"

    except (
        OSError,
        ValueError,
        pd.errors.ParserError,
    ) as exc:
        result["error"] = str(exc)

    return result


if __name__ == "__main__":
    from src.common.constants import (
        INITIAL_DATA_DIR,
        INITIAL_DATASET_NAME,
    )

    input_file = INITIAL_DATA_DIR / INITIAL_DATASET_NAME

    report = process_file_event(input_file)

    print("\nEVENT PROCESSOR")
    print("-" * 40)

    for key, value in report.items():
        print(f"{key}: {value}")
