
from src.orchestration import local_runner


def test_handle_new_file_success(monkeypatch, tmp_path):
    csv_file = tmp_path / "transactions.csv"
    csv_file.write_text("transaction_id\n1\n")

    expected_result = {
        "file_name": "transactions.csv",
        "status": "SUCCESS",
        "records_received": 1,
        "error": None,
    }

    def mock_process_file_event(file_path):
        return expected_result

    monkeypatch.setattr(
        local_runner,
        "process_file_event",
        mock_process_file_event,
    )

    result = local_runner.handle_new_file(csv_file)

    assert result == expected_result
    assert result["status"] == "SUCCESS"


def test_handle_new_file_logs_processing_error(monkeypatch, tmp_path, caplog):
    csv_file = tmp_path / "invalid.csv"
    csv_file.write_text("invalid data")

    expected_result = {
        "file_name": "invalid.csv",
        "status": "FAILED",
        "records_received": 0,
        "error": "Schema validation failed.",
    }

    monkeypatch.setattr(
        local_runner,
        "process_file_event",
        lambda file_path: expected_result,
    )

    with caplog.at_level("ERROR"):
        result = local_runner.handle_new_file(csv_file)

    assert result["status"] == "FAILED"
    assert "Schema validation failed." in caplog.text



def test_run_local_pipeline_stops_observer_on_keyboard_interrupt(
    monkeypatch,
):
    class FakeObserver:
        def __init__(self):
            self.stopped = False
            self.joined = False

        def stop(self):
            self.stopped = True

        def join(self):
            self.joined = True

    fake_observer = FakeObserver()
    captured = {}

    def mock_start_file_watcher(directory, callback):
        captured["directory"] = directory
        captured["callback"] = callback
        return fake_observer

    def mock_sleep(seconds):
        raise KeyboardInterrupt

    monkeypatch.setattr(
        local_runner,
        "start_file_watcher",
        mock_start_file_watcher,
    )
    monkeypatch.setattr(
        local_runner.time,
        "sleep",
        mock_sleep,
    )

    local_runner.run_local_pipeline()

    assert captured["directory"] == local_runner.INCREMENTAL_DATA_DIR
    assert captured["callback"] == local_runner.handle_new_file
    assert fake_observer.stopped is True
    assert fake_observer.joined is True
