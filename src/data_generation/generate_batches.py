
import csv
import random
from datetime import date, timedelta
from pathlib import Path

# PROJECT PATHS AND SETTINGS

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INITIAL_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "initial"
    / "Financial_Transactions_Dirty.csv"
)

BATCHES = {
    "batch_001": 100_000,
    "batch_002": 100_000,
    "batch_003": 150_000,
    "batch_004": 200_000,
    "batch_005": 200_000,
    "batch_006": 202_000,
}

COLUMNS = [
    "transaction_id",
    "transaction_date",
    "customer_id",
    "account_type",
    "transaction_type",
    "amount",
    "currency",
    "merchant",
    "transaction_status",
]

RANDOM_SEED = 20261202
DUPLICATE_RATE = 0.01
RESERVOIR_SIZE = 5_000

random.seed(RANDOM_SEED)

MERCHANTS = [
    "Amazon",
    "Walmart",
    "Target",
    "Costco",
    "Starbucks",
    "Apple",
    "Tesco",
    "eBay",
]

ACCOUNT_TYPES = ["Savings", "Checking", "Current"]
TRANSACTION_TYPES = ["Credit", "Debit"]
STATUSES = ["Completed", "Pending", "Failed"]


# FIND THE NEXT AVAILABLE TRANSACTION ID

def get_max_transaction_id(file_path):
    max_id = 0

    with file_path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != COLUMNS:
            raise ValueError(
                f"Unexpected CSV columns: {reader.fieldnames}"
            )

        for row in reader:
            try:
                transaction_id = int(row["transaction_id"])
                max_id = max(max_id, transaction_id)
            except (ValueError, TypeError):
                continue

    return max_id


# GENERATE A NEW TRANSACTION

def generate_transaction(transaction_id):
    start_date = date(2024, 1, 1)
    random_days = random.randint(0, 1_095)

    transaction_date = start_date + timedelta(days=random_days)

    record = {
        "transaction_id": transaction_id,
        "transaction_date": transaction_date.strftime("%m/%d/%Y"),
        "customer_id": random.randint(10_000, 99_999),
        "account_type": random.choice(ACCOUNT_TYPES),
        "transaction_type": random.choice(TRANSACTION_TYPES),
        "amount": round(random.uniform(5, 5_000), 2),
        "currency": "USD",
        "merchant": random.choice(MERCHANTS),
        "transaction_status": random.choice(STATUSES),
    }

    # Introduce controlled data-quality problems.

    if random.random() < 0.02:
        record["customer_id"] = ""

    if random.random() < 0.005:
        record["merchant"] = ""

    if random.random() < 0.005:
        record["transaction_date"] = "01/01/2099"

    if random.random() < 0.005:
        record["amount"] = round(
            -random.uniform(1, 1_000), 2
        )

    if random.random() < 0.005:
        record["account_type"] = "InvalidAccount"

    if random.random() < 0.005:
        record["transaction_status"] = "InvalidStatus"

    return record


# WRITE ONE INCREMENTAL BATCH

def generate_batch(
    batch_name,
    row_count,
    next_id,
    previous_reservoir,
):
    output_dir = (
        PROJECT_ROOT
        / "data"
        / "raw"
        / "incremental"
        / batch_name
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"transactions_{batch_name}.csv"

    duplicate_count = int(row_count * DUPLICATE_RATE)

    if batch_name == "batch_001":
        cross_batch_duplicates = 0
    else:
        cross_batch_duplicates = duplicate_count // 2

    within_batch_duplicates = (
        duplicate_count - cross_batch_duplicates
    )

    current_reservoir = []
    previous_records = previous_reservoir.copy()

    next_id_counter = next_id

    with output_file.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()

        # Generate new records first.
        new_record_count = row_count - duplicate_count

        for _ in range(new_record_count):
            record = generate_transaction(next_id_counter)
            next_id_counter += 1

            writer.writerow(record)

            if len(current_reservoir) < RESERVOIR_SIZE:
                current_reservoir.append(record.copy())

        # Add duplicates from the current batch.
        for _ in range(within_batch_duplicates):
            if not current_reservoir:
                raise RuntimeError("No records available for duplication.")

            duplicate = random.choice(current_reservoir)
            writer.writerow(duplicate)

        # Add duplicates from the previous batch.
        for _ in range(cross_batch_duplicates):
            if not previous_records:
                raise RuntimeError(
                    "No previous batch records available."
                )

            duplicate = random.choice(previous_records)
            writer.writerow(duplicate)

    print(
        f"{batch_name}: {row_count:,} rows | "
        f"{duplicate_count:,} deliberate duplicates | "
        f"Saved: {output_file.relative_to(PROJECT_ROOT)}"
    )

    return next_id_counter, current_reservoir


# GENERATE ALL SIX BATCHES

def main():
    if not INITIAL_FILE.exists():
        raise FileNotFoundError(
            f"Initial dataset not found: {INITIAL_FILE}"
        )

    print("Reading initial dataset...")

    next_id = get_max_transaction_id(INITIAL_FILE) + 1

    print(f"Next available transaction ID: {next_id:,}")
    print("Generating incremental batches...\n")

    previous_reservoir = []

    for batch_name, row_count in BATCHES.items():
        next_id, previous_reservoir = generate_batch(
            batch_name=batch_name,
            row_count=row_count,
            next_id=next_id,
            previous_reservoir=previous_reservoir,
        )

    total_rows = sum(BATCHES.values())

    print("\nBatch generation completed.")
    print(f"Total incremental records: {total_rows:,}")
    print(f"Random seed: {RANDOM_SEED}")


if __name__ == "__main__":
    main()
