
from pathlib import Path

import pandas as pd

from src.common.constants import EXPECTED_COLUMNS
from src.common.utils import validate_file_exists


def load_csv_file(
    file_path: str | Path,
    encoding: str = "utf-8",
) -> pd.DataFrame:
    """Load a CSV file and validate that it contains records."""

    path = validate_file_exists(file_path)

    try:
        df = pd.read_csv(path, encoding=encoding)
    except pd.errors.EmptyDataError as exc:
        raise ValueError(f"CSV file is empty: {path}") from exc
    except UnicodeDecodeError as exc:
        raise ValueError(
            f"Unable to decode CSV file using {encoding}: {path}"
        ) from exc

    if df.empty:
        raise ValueError(f"CSV file contains no data rows: {path}")

    return df


def validate_columns(
    df: pd.DataFrame,
    expected_columns: list[str] | None = None,
) -> dict:
    """Validate CSV columns against the expected schema."""

    expected = expected_columns or EXPECTED_COLUMNS

    actual_columns = list(df.columns)

    missing_columns = sorted(set(expected) - set(actual_columns))
    additional_columns = sorted(set(actual_columns) - set(expected))

    return {
        "valid": not missing_columns and not additional_columns,
        "expected_columns": expected,
        "actual_columns": actual_columns,
        "missing_columns": missing_columns,
        "additional_columns": additional_columns,
    }


def load_and_validate_csv(
    file_path: str | Path,
) -> tuple[pd.DataFrame, dict]:
    """Load a CSV file and return its schema validation result."""

    df = load_csv_file(file_path)
    schema_result = validate_columns(df)

    if not schema_result["valid"]:
        raise ValueError(
            "CSV schema validation failed. "
            f"Missing: {schema_result['missing_columns']}; "
            f"Additional: {schema_result['additional_columns']}"
        )

    return df, {
        "file_name": Path(file_path).name,
        "row_count": len(df),
        "column_count": len(df.columns),
        "schema_valid": True,
    }
