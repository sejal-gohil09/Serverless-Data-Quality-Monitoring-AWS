
import pandas as pd

from src.common.constants import QUALITY_RULES_FILE
from src.common.utils import load_yaml


def check_invalid_values(
    df: pd.DataFrame,
    rules_path=QUALITY_RULES_FILE,
) -> dict:
    """Validate transaction values against configured quality rules."""

    config = load_yaml(rules_path)
    rules = config["quality_framework"]["rules"]

    required_rule_columns = [
        "amount",
        "account_type",
        "transaction_type",
        "transaction_status",
        "currency",
    ]

    missing_columns = [
        column for column in required_rule_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Required columns are missing: {missing_columns}"
        )

    invalid_counts = {}

    # Validate negative transaction amounts.
    amount_rule = rules["transaction_amount"]

    if amount_rule.get("enabled", True):
        amount = pd.to_numeric(df["amount"], errors="coerce")
        invalid_counts["negative_amount"] = int(
            (amount < amount_rule.get("minimum_value", 0)).sum()
        )

    # Validate configured allowed values.
    value_rules = {
        "account_type": "account_type",
        "transaction_type": "transaction_type",
        "transaction_status": "transaction_status",
        "currency": "currency",
    }

    for rule_name, column in value_rules.items():
        rule = rules[rule_name]

        if not rule.get("enabled", True):
            continue

        allowed_values = rule["allowed_values"]

        invalid_mask = (
            df[column].notna()
            & ~df[column].isin(allowed_values)
        )

        invalid_counts[f"invalid_{column}"] = int(
            invalid_mask.sum()
        )

    total_invalid = sum(invalid_counts.values())

    return {
        "rule_name": "invalid_transaction_values",
        "status": "FAILED" if total_invalid > 0 else "PASSED",
        "total_records": len(df),
        "total_invalid_values": total_invalid,
        "invalid_counts": {
            name: count
            for name, count in invalid_counts.items()
            if count > 0
        },
    }


if __name__ == "__main__":
    from src.common.constants import (
        INITIAL_DATA_DIR,
        INITIAL_DATASET_NAME,
    )
    from src.ingestion.file_loader import load_csv_file

    dataset = INITIAL_DATA_DIR / INITIAL_DATASET_NAME
    transactions = load_csv_file(dataset)

    report = check_invalid_values(transactions)

    print("\nINVALID VALUE VALIDATION")
    print("-" * 45)
    print("Status:", report["status"])
    print("Total records:", report["total_records"])
    print("Total invalid values:", report["total_invalid_values"])
    print("Invalid value counts:")

    for rule, count in report["invalid_counts"].items():
        print(f"  {rule}: {count:,}")
