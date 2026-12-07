
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def ensure_directory(directory: str | Path) -> Path:
    """Create a directory if it does not already exist."""
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    return path


def calculate_file_hash(file_path: str | Path) -> str:
    """Calculate the SHA-256 hash of a file."""
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def load_json(file_path: str | Path) -> dict[str, Any]:
    """Load a JSON file."""
    path = Path(file_path)

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise TypeError(f"Expected a JSON object in {path}")

    return data


def save_json(data: dict[str, Any], file_path: str | Path) -> Path:
    """Save a dictionary as formatted JSON."""
    path = Path(file_path)
    ensure_directory(path.parent)

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, default=str)

    return path


def get_utc_timestamp() -> str:
    """Return the current UTC timestamp in ISO 8601 format."""
    return datetime.now(UTC).isoformat()


def load_yaml(file_path: str | Path) -> dict[str, Any]:
    """Load a YAML configuration file."""
    import yaml

    path = Path(file_path)

    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise TypeError(f"Expected a YAML mapping in {path}")

    return data


def validate_file_exists(file_path: str | Path) -> Path:
    """Check that a file exists and return its resolved path."""
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"Required file does not exist: {path}")    

    return path.resolve()
