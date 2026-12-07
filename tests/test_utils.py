
import json

import pytest

from src.common.utils import (
    calculate_file_hash,
    ensure_directory,
    get_utc_timestamp,
    load_json,
    load_yaml,
    save_json,
    validate_file_exists,
)


def test_ensure_directory_creates_directory(tmp_path):
    directory = tmp_path / "new_folder"

    result = ensure_directory(directory)

    assert directory.exists()
    assert directory.is_dir()
    assert result == directory


def test_ensure_directory_accepts_existing_directory(tmp_path):
    result = ensure_directory(tmp_path)

    assert result == tmp_path
    assert tmp_path.is_dir()


def test_calculate_file_hash_returns_sha256(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("hello world", encoding="utf-8")

    result = calculate_file_hash(file_path)

    assert len(result) == 64
    assert result == (
        "b94d27b9934d3e08a52e52d7da7dabfac484efe37a5380ee"
        "9088f7ace2efcde9"
    )


def test_calculate_file_hash_rejects_missing_file(tmp_path):
    missing_file = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        calculate_file_hash(missing_file)


def test_load_json_reads_dictionary(tmp_path):
    file_path = tmp_path / "sample.json"
    file_path.write_text(
        json.dumps({"name": "test", "records": 10}),
        encoding="utf-8",
    )

    result = load_json(file_path)

    assert result == {"name": "test", "records": 10}


def test_load_json_rejects_non_dictionary(tmp_path):
    file_path = tmp_path / "sample.json"
    file_path.write_text(json.dumps([1, 2, 3]), encoding="utf-8")

    with pytest.raises(TypeError, match="Expected a JSON object"):
        load_json(file_path)


def test_save_json_creates_file_and_parent_directory(tmp_path):
    file_path = tmp_path / "reports" / "result.json"

    result = save_json(
        {"status": "SUCCESS", "records": 100},
        file_path,
    )

    assert result == file_path
    assert file_path.exists()

    with file_path.open("r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data["status"] == "SUCCESS"
    assert saved_data["records"] == 100


def test_get_utc_timestamp_returns_utc_iso_format():
    result = get_utc_timestamp()

    assert result.endswith("+00:00")


def test_load_yaml_reads_mapping(tmp_path):
    file_path = tmp_path / "config.yaml"
    file_path.write_text(
        "project:\n  name: test_project\n  version: '1.0'\n",
        encoding="utf-8",
    )

    result = load_yaml(file_path)

    assert result["project"]["name"] == "test_project"
    assert result["project"]["version"] == "1.0"


def test_load_yaml_rejects_non_mapping(tmp_path):
    file_path = tmp_path / "config.yaml"
    file_path.write_text("- item_one\n- item_two\n", encoding="utf-8")

    with pytest.raises(TypeError, match="Expected a YAML mapping"):
        load_yaml(file_path)


def test_validate_file_exists_returns_resolved_path(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("test", encoding="utf-8")

    result = validate_file_exists(file_path)

    assert result == file_path.resolve()


def test_validate_file_exists_rejects_missing_file(tmp_path):
    missing_file = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        validate_file_exists(missing_file)
