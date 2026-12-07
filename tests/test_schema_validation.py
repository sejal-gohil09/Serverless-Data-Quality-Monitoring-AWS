
import pandas as pd

from src.common.constants import EXPECTED_COLUMNS
from src.validation.schema_validation import validate_schema


def create_valid_dataframe():
    return pd.DataFrame(columns=EXPECTED_COLUMNS)


def test_schema_validation_passes_for_expected_columns():
    df = create_valid_dataframe()

    report = validate_schema(df)

    assert report["status"] == "PASSED"
    assert report["missing_columns"] == []
    assert report["additional_columns"] == []
    assert report["column_order_matches"] is True


def test_schema_validation_detects_missing_columns():
    df = create_valid_dataframe().drop(columns=["merchant"])

    report = validate_schema(df)

    assert report["status"] == "FAILED"
    assert "merchant" in report["missing_columns"]


def test_schema_validation_detects_additional_columns():
    df = create_valid_dataframe()
    df["unexpected_column"] = []

    report = validate_schema(df)

    assert report["status"] == "FAILED"
    assert "unexpected_column" in report["additional_columns"]


def test_schema_validation_reports_column_order_difference():
    df = create_valid_dataframe()[list(reversed(EXPECTED_COLUMNS))]

    report = validate_schema(df)

    assert report["status"] == "PASSED"
    assert report["column_order_matches"] is False
