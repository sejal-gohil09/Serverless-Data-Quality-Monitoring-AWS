
import logging
import time
from pathlib import Path

import pandas as pd

from src.common.constants import (
    EXPECTED_COLUMNS,
    INCREMENTAL_DATA_DIR,
    INITIAL_DATA_DIR,
    INITIAL_DATASET_NAME,
    QUALITY_RULES_FILE,
)
from src.common.utils import load_yaml
from src.incremental.idempotency import record_processed_batch
from src.incremental.incremental_loader import load_incremental_batch
from src.incremental.transaction_audit import (
    find_cross_batch_duplicates,
    record_transaction_ids,
)
from src.ingestion.file_loader import load_csv_file
from src.monitoring.alert_manager import AlertManager
from src.monitoring.metrics_collector import MetricsCollector
from src.processing.clean_records import separate_valid_records
from src.processing.reject_records import save_rejected_records
from src.reporting.quality_report import QualityReportGenerator
from src.validation.duplicate_checks import check_duplicate_transactions
from src.validation.freshness_checks import check_data_freshness
from src.validation.invalid_value_checks import check_invalid_values
from src.validation.null_checks import check_null_values
from src.validation.schema_validation import validate_schema

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIRECTORY = PROJECT_ROOT / "data" / "processed"


def _load_quality_configuration() -> dict:
    """Load the project's quality configuration."""
    config = load_yaml(QUALITY_RULES_FILE)

    try:
        return config["quality_framework"]
    except KeyError as exc:
        raise ValueError(
            "Missing quality_framework configuration."
        ) from exc


def _normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply configured categorical normalisation.

    Examples:
        checking -> Checking
        Chk -> Checking
        Complete -> Completed
    """
    normalized_df = df.copy()

    framework = _load_quality_configuration()
    normalization = framework.get("normalization", {})

    if not normalization.get("enabled", False):
        return normalized_df

    rules = framework["rules"]

    for rule_name, settings in normalization.items():
        if rule_name == "enabled" or not isinstance(settings, dict):
            continue

        rule = rules.get(rule_name, {})
        column = rule.get("column", rule_name)

        if column not in normalized_df.columns:
            continue

        aliases = {
            str(alias).strip().casefold(): canonical
            for alias, canonical in settings.get(
                "aliases", {}
            ).items()
        }

        allowed_values = rule.get("allowed_values", [])

        canonical_values = {
            str(value).strip().casefold(): value
            for value in allowed_values
        }

        def normalize_value(
            value,
            aliases=aliases,
            settings=settings,
            canonical_values=canonical_values,
        ):
            if pd.isna(value):
                return value

            cleaned_value = str(value).strip()
            lookup_value = cleaned_value.casefold()

            if lookup_value in aliases:
                return aliases[lookup_value]

            if (
                settings.get("case_normalization", False)
                and lookup_value in canonical_values
            ):
                return canonical_values[lookup_value]

            return cleaned_value

        normalized_df[column] = normalized_df[column].map(
            normalize_value
        )

    return normalized_df


def _build_validation_masks(
    df: pd.DataFrame,
    check_across_batches: bool = False,
) -> tuple[list[pd.Series], dict]:
    """
    Build row-level validation masks and validation reports.

    True in a mask means that the record fails that validation rule.
    """
    framework = _load_quality_configuration()
    rules = framework["rules"]

    validation_results = {}
    masks = []

    # ---------------------------------------------------------
    # 1. Schema validation
    # ---------------------------------------------------------

    schema_rule = rules.get("schema_validation", {})

    if schema_rule.get("enabled", True):
        schema_result = validate_schema(df)
    else:
        schema_result = {
            "rule_name": "schema_validation",
            "status": "SKIPPED",
        }

    validation_results["schema"] = schema_result

    if schema_result["status"] == "FAILED":
        masks.append(
            pd.Series(True, index=df.index, dtype=bool)
        )
        return masks, validation_results

    # ---------------------------------------------------------
    # 2. Required fields and null validation
    # ---------------------------------------------------------

    required_rule = rules.get("required_fields", {})

    if required_rule.get("enabled", True):
        required_columns = required_rule["columns"]

        null_result = check_null_values(
            df,
            required_columns=required_columns,
        )

        validation_results["nulls"] = null_result

        null_mask = df[required_columns].isna().any(axis=1)

        for column in required_columns:
            if (
                pd.api.types.is_object_dtype(df[column])
                or pd.api.types.is_string_dtype(df[column])
            ):
                blank_mask = (
                    df[column]
                    .astype("string")
                    .str.strip()
                    .eq("")
                    .fillna(False)
                )

                null_mask |= blank_mask

        masks.append(null_mask)

    # ---------------------------------------------------------
    # 3. Duplicate transaction ID validation
    # ---------------------------------------------------------

    duplicate_rule = rules.get(
        "duplicate_transactions", {}
    )

    if duplicate_rule.get("enabled", True):
        unique_keys = duplicate_rule.get(
            "unique_key",
            ["transaction_id"],
        )

        if len(unique_keys) != 1:
            raise ValueError(
                "The current duplicate checker supports "
                "one unique key only."
            )

        unique_key = unique_keys[0]

        if unique_key not in df.columns:
            raise ValueError(
                f"Duplicate key column '{unique_key}' is missing."
            )

        duplicate_mask, duplicate_result = (
            check_duplicate_transactions(df)
        )

        validation_results["duplicates"] = duplicate_result

        if (
            duplicate_rule.get("duplicate_policy")
            == "quarantine_all_occurrences"
        ):
            masks.append(duplicate_mask)
        else:
            raise ValueError(
                "Unsupported business-key duplicate policy."
            )

    # Cross-batch duplicate detection
    if (
            check_across_batches
            and duplicate_rule.get("check_across_batches", False)
        ):
            cross_batch_mask, cross_batch_result = (
                find_cross_batch_duplicates(
                    df,
                    unique_key=unique_key,
                )
            )

            validation_results["cross_batch_duplicates"] = (
                cross_batch_result
            )

            masks.append(cross_batch_mask)
    # ---------------------------------------------------------
    # 4. Exact duplicate row validation
    # ---------------------------------------------------------

    exact_duplicate_rule = rules.get(
        "exact_duplicates", {}
    )

    if exact_duplicate_rule.get("enabled", False):
        exact_duplicate_mask = df.duplicated(
            keep="first"
        )

        validation_results["exact_duplicates"] = {
            "rule_name": "exact_duplicates",
            "status": (
                "FAILED"
                if exact_duplicate_mask.any()
                else "PASSED"
            ),
            "total_records": len(df),
            "duplicate_record_count": int(
                exact_duplicate_mask.sum()
            ),
        }

        if (
            exact_duplicate_rule.get("duplicate_policy")
            == "keep_first_quarantine_rest"
        ):
            masks.append(exact_duplicate_mask)

    # ---------------------------------------------------------
    # 5. Invalid-value validation
    # ---------------------------------------------------------

    invalid_result = check_invalid_values(df)

    validation_results["invalid_values"] = invalid_result

    invalid_mask = pd.Series(
        False,
        index=df.index,
        dtype=bool,
    )

    # Categorical fields
    categorical_rules = [
        "account_type",
        "transaction_type",
        "transaction_status",
        "currency",
    ]

    for rule_name in categorical_rules:
        rule = rules.get(rule_name, {})

        if not rule.get("enabled", False):
            continue

        column = rule.get("column", rule_name)

        if column not in df.columns:
            continue

        allowed_values = rule.get("allowed_values", [])

        column_mask = (
            df[column].notna()
            & ~df[column].isin(allowed_values)
        )

        invalid_mask |= column_mask

    # Customer ID numeric validation
    customer_rule = rules.get("customer_id", {})

    if customer_rule.get("enabled", False):
        customer_column = customer_rule.get(
            "column",
            "customer_id",
        )

        numeric_customer_ids = pd.to_numeric(
            df[customer_column],
            errors="coerce",
        )

        invalid_mask |= (
            df[customer_column].notna()
            & numeric_customer_ids.isna()
        )

    # Transaction amount numeric and minimum-value validation
    amount_rule = rules.get("transaction_amount", {})

    if amount_rule.get("enabled", False):
        amount_column = amount_rule.get("column", "amount")

        numeric_amounts = pd.to_numeric(
            df[amount_column],
            errors="coerce",
        )

        invalid_mask |= (
            df[amount_column].notna()
            & numeric_amounts.isna()
        )

        if amount_rule.get("reject_negative_values", False):
            invalid_mask |= numeric_amounts.lt(0).fillna(False)

        minimum_value = amount_rule.get("minimum_value")

        if minimum_value is not None:
            invalid_mask |= (
                numeric_amounts.lt(minimum_value).fillna(False)
            )

    masks.append(invalid_mask)

    # ---------------------------------------------------------
    # 6. Transaction date validation
    # ---------------------------------------------------------

    date_rule = rules.get("transaction_date", {})

    if date_rule.get("enabled", False):
        date_column = date_rule.get(
            "column",
            "transaction_date",
        )

        accepted_formats = date_rule.get(
            "accepted_formats",
            ["%m/%d/%Y"],
        )

        dates = pd.Series(
            pd.NaT,
            index=df.index,
            dtype="datetime64[ns]",
        )

        for date_format in accepted_formats:
            parsed_dates = pd.to_datetime(
                df[date_column],
                format=date_format,
                errors="coerce",
            )

            dates = dates.fillna(parsed_dates)

        invalid_date_mask = dates.isna()

        if date_rule.get("reject_future_dates", False):
            today = pd.Timestamp.now(tz="UTC").date()

            future_mask = (
                dates.dt.date > today
            ).fillna(False)

            invalid_date_mask |= future_mask

        masks.append(invalid_date_mask)

        validation_results["transaction_date"] = {
            "rule_name": "transaction_date",
            "status": (
                "FAILED"
                if invalid_date_mask.any()
                else "PASSED"
            ),
            "total_records": len(df),
            "invalid_date_count": int(
                dates.isna().sum()
            ),
            "future_date_count": int(
                (
                    (dates.dt.date > today).fillna(False)
                    if date_rule.get("reject_future_dates", False)
                    else pd.Series(False, index=df.index)
                ).sum()
            ),
        }

    # ---------------------------------------------------------
    # 7. Freshness monitoring
    # ---------------------------------------------------------

    freshness_rule = rules.get(
        "freshness_monitoring", {}
    )

    if freshness_rule.get("enabled", True):
        freshness_result = check_data_freshness(
            df,
            date_column=freshness_rule.get(
                "column",
                "transaction_date",
            ),
            max_age_days=freshness_rule.get(
                "max_age_days",
                365,
            ),
        )

        validation_results["freshness"] = freshness_result

        # Historical records are not rejected solely for being old.
        # Freshness is a monitoring result, not a rejection mask.

    return masks, validation_results


def run_pipeline(
    file_path: str | Path,
    batch_name: str,
    incremental: bool = True,
) -> dict:
    """
    Execute the complete data-quality pipeline for one CSV file.
    """
    start_time = time.perf_counter()
    path = Path(file_path)

    result = {
        "batch_name": batch_name,
        "file_name": path.name,
        "status": "FAILED",
        "records_received": 0,
        "valid_records": 0,
        "rejected_records": 0,
        "reason": None,
        "validation_results": {},
        "alerts": [],
    }

    try:
        # -----------------------------------------------------
        # 1. Load the data
        # -----------------------------------------------------

        if incremental:
            df, load_report = load_incremental_batch(
                file_path=path,
                batch_name=batch_name,
                record_success=False,
            )

            if load_report["status"] == "SKIPPED":
                result.update(load_report)
                return result

        else:
            
            df = load_csv_file(path)

        result["records_received"] = len(df)

        # -----------------------------------------------------
        # 2. Validate the expected input columns
        # -----------------------------------------------------

        actual_columns = list(df.columns)

        if actual_columns != EXPECTED_COLUMNS:
            raise ValueError(
                "Input CSV columns do not match the expected "
                f"schema. Expected: {EXPECTED_COLUMNS}. "
                f"Received: {actual_columns}"
            )

        # -----------------------------------------------------
        # 3. Normalise categorical values
        # -----------------------------------------------------

        df = _normalize_dataframe(df)

        # -----------------------------------------------------
        # 4. Build validation masks
        # -----------------------------------------------------

        validation_masks, validation_results = (
            _build_validation_masks(
                df,
                check_across_batches=incremental,
            )
        )

        result["validation_results"] = validation_results

        # -----------------------------------------------------
        # 5. Separate valid and rejected records
        # -----------------------------------------------------

        valid_df, rejected_df = separate_valid_records(
            df,
            validation_masks,
        )

        result["valid_records"] = len(valid_df)
        result["rejected_records"] = len(rejected_df)

        # -----------------------------------------------------
        # 6. Save processed records
        # -----------------------------------------------------

        PROCESSED_DIRECTORY.mkdir(
            parents=True,
            exist_ok=True,
        )

        processed_file = (
            PROCESSED_DIRECTORY
            / f"{batch_name}_valid.csv"
        )

        valid_df.to_csv(
            processed_file,
            index=False,
        )

        try:
            result["processed_file"] = str(
                processed_file.relative_to(PROJECT_ROOT)
            )
        except ValueError:
            result["processed_file"] = str(processed_file)

        # -----------------------------------------------------
        # 7. Save rejected records
        # -----------------------------------------------------

        reject_report = save_rejected_records(
            rejected_df,
            batch_name=batch_name,
        )

        result["reject_report"] = reject_report

        # -----------------------------------------------------
        # 8. Generate quality report
        # -----------------------------------------------------

        quality_report = QualityReportGenerator().generate_report(
            batch_name=batch_name,
            total_records=len(df),
            valid_records=len(valid_df),
            rejected_records=len(rejected_df),
            validation_results=validation_results,
        )

        result["quality_report"] = quality_report

        # -----------------------------------------------------
        # 9. Collect processing metrics
        # -----------------------------------------------------

        processing_duration = (
            time.perf_counter() - start_time
        )

        metrics = MetricsCollector().collect_metrics(
            total_records=len(df),
            valid_records=len(valid_df),
            rejected_records=len(rejected_df),
            processing_duration_seconds=processing_duration,
            quality_failures=len(rejected_df),
        )

        result["metrics"] = metrics

        # -----------------------------------------------------
        # 10. Evaluate monitoring alerts
        # -----------------------------------------------------

        alerts = AlertManager().evaluate(
            total_records=len(df),
            rejected_records=len(rejected_df),
            pipeline_status="SUCCESS",
        )

        result["alerts"] = alerts
        
        # Record transaction IDs from successfully processed records
        transaction_audit_result = record_transaction_ids(
            valid_df,
            batch_name=batch_name,
        )

        result["transaction_audit"] = transaction_audit_result

        # -----------------------------------------------------
        # 11. Record successful incremental processing
        # -----------------------------------------------------

        if incremental:
            record_processed_batch(
                path,
                batch_name,
            )

        result["status"] = "SUCCESS"

        logger.info(
            "Pipeline completed for %s: received=%s, valid=%s, "
            "rejected=%s",
            batch_name,
            len(df),
            len(valid_df),
            len(rejected_df),
        )

    except Exception as exc:
        result["reason"] = str(exc)

        logger.exception(
            "Pipeline failed for batch %s",
            batch_name,
        )

    return result


def run_initial_pipeline() -> dict:
    """Run the pipeline against the initial dataset."""
    initial_file = (
        INITIAL_DATA_DIR / INITIAL_DATASET_NAME
    )

    return run_pipeline(
        file_path=initial_file,
        batch_name="initial",
        incremental=False,
    )


def run_all_incremental_batches() -> list[dict]:
    """Discover and process all configured incremental batches."""
    results = []

    for batch_directory in sorted(
        INCREMENTAL_DATA_DIR.glob("batch_*")
    ):
        batch_name = batch_directory.name

        file_path = (
            batch_directory
            / f"transactions_{batch_name}.csv"
        )

        if not file_path.is_file():
            logger.warning(
                "Incremental batch file not found: %s",
                file_path,
            )
            continue

        result = run_pipeline(
            file_path=file_path,
            batch_name=batch_name,
            incremental=True,
        )

        results.append(result)

    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    initial_result = run_initial_pipeline()
    print("INITIAL PIPELINE RESULT")
    print(initial_result)

    if initial_result["status"] == "SUCCESS":
        incremental_results = run_all_incremental_batches()

        print("\nINCREMENTAL PIPELINE RESULTS")
        for batch_result in incremental_results:
            print(batch_result)
