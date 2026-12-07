
import logging
from pathlib import Path

import pytest
from watchdog.events import DirCreatedEvent, FileCreatedEvent

import src.ingestion.file_watcher as file_watcher_module
from src.ingestion.file_watcher import (
    CSVFileEventHandler,
    start_file_watcher,
)


def test_csv_file_triggers_callback(tmp_path):
    csv_file = tmp_path / "transactions.csv"
    csv_file.write_text("transaction_id\n1\n")

    received_files = []
    handler = CSVFileEventHandler(
        callback=lambda path: received_files.append(path)
    )

    handler.on_created(FileCreatedEvent(str(csv_file)))

    assert received_files == [csv_file]


def test_non_csv_file_is_ignored(tmp_path):
    text_file = tmp_path / "notes.txt"
    text_file.write_text("Ignore this file")

    received_files = []
    handler = CSVFileEventHandler(
        callback=lambda path: received_files.append(path)
    )

    handler.on_created(FileCreatedEvent(str(text_file)))

    assert received_files == []


def test_directory_event_is_ignored(tmp_path):
    received_files = []
    handler = CSVFileEventHandler(
        callback=lambda path: received_files.append(path)
    )

    directory = tmp_path / "new_folder"
    directory.mkdir()

    handler.on_created(DirCreatedEvent(str(directory)))

    assert received_files == []


def test_start_watcher_rejects_missing_directory(tmp_path):
    missing_directory = tmp_path / "missing"

    with pytest.raises(FileNotFoundError):
        start_file_watcher(
            directory=missing_directory,
            callback=lambda path: None,
        )


def test_start_watcher_requires_callback(tmp_path):
    with pytest.raises(ValueError, match="callback"):
        start_file_watcher(
            directory=tmp_path,
            callback=None,
        )


def test_csv_file_callback_receives_path_object(tmp_path):
    csv_file = tmp_path / "batch.csv"
    csv_file.write_text("transaction_id\n1\n")

    received_files = []
    handler = CSVFileEventHandler(
        callback=lambda path: received_files.append(path)
    )

    handler.on_created(FileCreatedEvent(str(csv_file)))

    assert len(received_files) == 1
    assert isinstance(received_files[0], Path)


def test_csv_file_retries_when_temporarily_unavailable(
    tmp_path,
    monkeypatch,
):
    csv_file = tmp_path / "transactions.csv"
    csv_file.write_text("transaction_id\n1\n")

    received_files = []
    attempts = {"count": 0}

    original_open = Path.open

    def simulated_open(self, *args, **kwargs):
        if self == csv_file:
            attempts["count"] += 1

            if attempts["count"] == 1:
                raise PermissionError("File is still being written")

        return original_open(self, *args, **kwargs)

    monkeypatch.setattr(Path, "open", simulated_open)
    monkeypatch.setattr(
        file_watcher_module.time,
        "sleep",
        lambda seconds: None,
    )

    handler = CSVFileEventHandler(
        callback=lambda path: received_files.append(path)
    )

    handler.on_created(FileCreatedEvent(str(csv_file)))

    assert attempts["count"] == 2
    assert received_files == [csv_file]


def test_csv_file_logs_error_after_all_retries_fail(
    tmp_path,
    monkeypatch,
    caplog,
):
    csv_file = tmp_path / "transactions.csv"
    csv_file.write_text("transaction_id\n1\n")

    received_files = []

    def simulated_open(self, *args, **kwargs):
        if self == csv_file:
            raise PermissionError("File is still being written")

        return original_open(self, *args, **kwargs)

    original_open = Path.open

    monkeypatch.setattr(Path, "open", simulated_open)
    monkeypatch.setattr(
        file_watcher_module.time,
        "sleep",
        lambda seconds: None,
    )

    handler = CSVFileEventHandler(
        callback=lambda path: received_files.append(path)
    )

    with caplog.at_level(logging.ERROR):
        handler.on_created(FileCreatedEvent(str(csv_file)))

    assert received_files == []
    assert "Unable to access completed CSV file" in caplog.text


def test_start_watcher_starts_observer(tmp_path, monkeypatch):
    class FakeObserver:
        def __init__(self):
            self.scheduled_handler = None
            self.scheduled_path = None
            self.recursive = None
            self.started = False

        def schedule(self, handler, path, recursive=False):
            self.scheduled_handler = handler
            self.scheduled_path = path
            self.recursive = recursive

        def start(self):
            self.started = True

    fake_observer = FakeObserver()

    monkeypatch.setattr(
        file_watcher_module,
        "Observer",
        lambda: fake_observer,
    )

    observer = start_file_watcher(
        directory=tmp_path,
        callback=lambda path: None,
    )

    assert observer is fake_observer
    assert observer.started is True
    assert observer.scheduled_path == str(tmp_path)
    assert observer.recursive is True
    assert isinstance(
        observer.scheduled_handler,
        CSVFileEventHandler,
    )
