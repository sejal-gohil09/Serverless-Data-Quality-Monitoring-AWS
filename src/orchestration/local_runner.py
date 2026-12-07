
import logging
import time

from src.common.constants import INCREMENTAL_DATA_DIR
from src.ingestion.file_watcher import start_file_watcher
from src.orchestration.event_processor import process_file_event

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


def handle_new_file(file_path):
    """Process a newly detected CSV file."""

    logger.info("New file detected: %s", file_path)

    result = process_file_event(file_path)

    logger.info(
        "Processing completed | File: %s | Status: %s | Records: %s",
        result["file_name"],
        result["status"],
        result["records_received"],
    )

    if result["error"]:
        logger.error("Processing error: %s", result["error"])

    return result


def run_local_pipeline():
    """Start the local file-watching pipeline."""

    logger.info("Starting local data quality pipeline")
    logger.info("Monitoring directory: %s", INCREMENTAL_DATA_DIR)

    observer = start_file_watcher(
        INCREMENTAL_DATA_DIR,
        handle_new_file,
    )

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping local pipeline")
        observer.stop()

    observer.join()


if __name__ == "__main__":
    run_local_pipeline()
