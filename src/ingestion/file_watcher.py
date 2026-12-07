
import logging
import time
from collections.abc import Callable
from pathlib import Path

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

from src.common.constants import INCREMENTAL_DATA_DIR

logger = logging.getLogger(__name__)


class CSVFileEventHandler(FileSystemEventHandler):
    """Detect newly created CSV files in the incremental data directory."""

    def __init__(self, callback: Callable[[Path], None]):
        self.callback = callback

    def on_created(self, event: FileSystemEvent) -> None:
        if event.is_directory:
            return

        file_path = Path(event.src_path)

        if file_path.suffix.lower() != ".csv":
            return

        logger.info("New CSV file detected: %s", file_path)

        # Allow time for the file-writing process to finish.
        for attempt in range(10):
            try:
                with file_path.open("rb"):
                    pass
                self.callback(file_path)
                return
            except (PermissionError, OSError):
                logger.warning(
                    "File is not ready yet: %s (attempt %s)",
                    file_path,
                    attempt + 1,
                )
                time.sleep(1)

        logger.error("Unable to access completed CSV file: %s", file_path)


def start_file_watcher(
    directory: str | Path = INCREMENTAL_DATA_DIR,
    callback: Callable[[Path], None] | None = None,
) -> Observer:
    """Start watching a directory for new CSV files."""

    watch_directory = Path(directory)

    if not watch_directory.is_dir():
        raise FileNotFoundError(
            f"Watch directory does not exist: {watch_directory}"
        )

    if callback is None:
        raise ValueError("A callback function must be provided.")

    event_handler = CSVFileEventHandler(callback)

    observer = Observer()
    observer.schedule(
        event_handler,
        str(watch_directory),
        recursive=True,
    )

    observer.start()

    logger.info("File watcher started: %s", watch_directory)

    return observer


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    def handle_new_file(file_path: Path) -> None:
        print(f"New incremental file received: {file_path}")

    observer = start_file_watcher(callback=handle_new_file)

    print("Watching for new CSV files. Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        observer.join()
        print("File watcher stopped.")
