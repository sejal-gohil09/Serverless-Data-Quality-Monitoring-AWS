
import json
from pathlib import Path

from src.common.constants import PROJECT_ROOT
from src.common.utils import ensure_directory, get_utc_timestamp
from src.incremental.file_hash import calculate_sha256

AUDIT_DIRECTORY = PROJECT_ROOT / "reports" / "execution_logs"
AUDIT_FILE = AUDIT_DIRECTORY / "processed_batches.json"


def load_processed_batches() -> dict:
    """Load previously processed batch records."""

    if not AUDIT_FILE.exists():
        return {}

    with AUDIT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise TypeError("Invalid processed batch audit file.")

    return data


def is_batch_processed(file_path: str | Path) -> bool:
    """Check whether an identical file was previously processed."""

    file_hash = calculate_sha256(file_path)
    processed_batches = load_processed_batches()

    return any(
        record.get("sha256") == file_hash
        for record in processed_batches.values()
    )


def record_processed_batch(
    file_path: str | Path,
    batch_name: str,
) -> dict:
    """Record a successfully processed batch."""

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"Batch file not found: {path}")

    file_hash = calculate_sha256(path)
    processed_batches = load_processed_batches()

    if any(
        record.get("sha256") == file_hash
        for record in processed_batches.values()
    ):
        raise ValueError(
            f"Identical batch content already processed: {batch_name}"
        )

    record = {
        "batch_name": batch_name,
        "file_name": path.name,
        "sha256": file_hash,
        "processed_at": get_utc_timestamp(),
        "status": "SUCCESS",
    }

    processed_batches[batch_name] = record

    ensure_directory(AUDIT_DIRECTORY)

    with AUDIT_FILE.open("w", encoding="utf-8") as file:
        json.dump(processed_batches, file, indent=4)

    return record


def reset_processed_batches() -> None:
    """Reset the local audit file for testing purposes."""

    if AUDIT_FILE.exists():
        AUDIT_FILE.unlink()


if __name__ == "__main__":
    print("Idempotency module loaded successfully.")
    print("Audit file:", AUDIT_FILE)
