
import hashlib
from pathlib import Path


def calculate_sha256(
    file_path: str | Path,
    chunk_size: int = 1024 * 1024,
) -> str:
    """Calculate the SHA-256 checksum of a file."""

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(chunk_size), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def compare_file_hashes(
    first_file: str | Path,
    second_file: str | Path,
) -> bool:
    """Return True when two files have identical content."""

    return calculate_sha256(first_file) == calculate_sha256(second_file)


def get_file_metadata(file_path: str | Path) -> dict:
    """Return basic file metadata and its SHA-256 checksum."""

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    return {
        "file_name": path.name,
        "file_path": str(path.resolve()),
        "file_size_bytes": path.stat().st_size,
        "sha256": calculate_sha256(path),
    }
