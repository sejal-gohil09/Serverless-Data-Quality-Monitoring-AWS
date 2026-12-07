

from src.incremental import idempotency


def test_new_batch_is_not_processed(tmp_path, monkeypatch):
    monkeypatch.setattr(
        idempotency,
        "AUDIT_FILE",
        tmp_path / "processed.json",
    )

    idempotency.reset_processed_batches()

    test_file = tmp_path / "batch_001.csv"
    test_file.write_text("transaction_id\n1001\n", encoding="utf-8")

    assert idempotency.is_batch_processed(test_file) is False


def test_recorded_batch_is_processed(tmp_path, monkeypatch):
    monkeypatch.setattr(
        idempotency,
        "AUDIT_FILE",
        tmp_path / "processed.json",
    )

    idempotency.reset_processed_batches()

    test_file = tmp_path / "batch_001.csv"
    test_file.write_text("transaction_id\n1001\n", encoding="utf-8")

    idempotency.record_processed_batch(test_file, "batch_001")

    assert idempotency.is_batch_processed(test_file) is True


def test_same_file_hash_is_not_processed_twice(tmp_path, monkeypatch):
    monkeypatch.setattr(
        idempotency,
        "AUDIT_FILE",
        tmp_path / "processed.json",
    )

    idempotency.reset_processed_batches()

    first_file = tmp_path / "batch_001.csv"
    second_file = tmp_path / "batch_002.csv"

    first_file.write_text("transaction_id\n1001\n", encoding="utf-8")
    second_file.write_text("transaction_id\n1001\n", encoding="utf-8")

    idempotency.record_processed_batch(first_file, "batch_001")

    assert idempotency.is_batch_processed(second_file) is True


def test_reset_processed_batches_clears_audit(tmp_path, monkeypatch):
    monkeypatch.setattr(
        idempotency,
        "AUDIT_FILE",
        tmp_path / "processed.json",
    )

    idempotency.reset_processed_batches()

    test_file = tmp_path / "batch_001.csv"
    test_file.write_text("transaction_id\n1001\n", encoding="utf-8")

    idempotency.record_processed_batch(test_file, "batch_001")

    idempotency.reset_processed_batches()

    assert idempotency.load_processed_batches() == {}
