
from pathlib import Path

import pandas as pd


def save_rejected_records(
    rejected_df: pd.DataFrame,
    output_directory: str | Path = "data/rejected",
    batch_name: str = "initial",
) -> dict:
    """Save rejected transactions to a separate CSV file."""

    output_path = Path(output_directory)
    output_path.mkdir(parents=True, exist_ok=True)

    file_path = output_path / f"{batch_name}_rejected.csv"

    rejected_df.to_csv(file_path, index=False)

    return {
        "status": "SUCCESS",
        "batch_name": batch_name,
        "rejected_records": len(rejected_df),
        "output_file": str(file_path),
    }


if __name__ == "__main__":
    sample = pd.DataFrame(
        {
            "transaction_id": [1001, 1002],
            "amount": [-50, 100],
            "rejection_reason": [
                "Negative transaction amount",
                "Missing required field",
            ],
        }
    )

    result = save_rejected_records(sample)

    print("\nREJECTED RECORDS")
    print("-" * 40)
    print("Status:", result["status"])
    print("Rejected records:", result["rejected_records"])
    print("Output file:", result["output_file"])
