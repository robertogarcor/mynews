"""Entry point for Mi News pipeline."""

from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path

from dotenv import load_dotenv

from src.crew import MiNewsCrew


def main() -> None:
    """Run the Mi News CrewAI pipeline."""
    env_path = Path(__file__).parent / ".env"
    load_dotenv(env_path)

    log_level = os.environ.get("CREWAI_LOGGING_LEVEL", "INFO")
    log_format = "[%(asctime)s] %(levelname)s %(name)s: %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    logging.basicConfig(
        level=log_level,
        format=log_format,
        datefmt=date_format,
    )

    # File logging (configurable via env)
    log_enabled = os.environ.get("LOG_FILE_ENABLED", "true").lower() == "true"
    if log_enabled:
        log_path = os.environ.get("LOG_FILE_PATH", "logs/mi_news.log")
        log_max_size = int(os.environ.get("LOG_FILE_MAX_SIZE", "5000000"))
        log_backup_count = int(os.environ.get("LOG_FILE_BACKUP_COUNT", "3"))

        log_file = Path(__file__).parent / log_path
        log_file.parent.mkdir(parents=True, exist_ok=True)

        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=log_max_size,
            backupCount=log_backup_count,
        )
        file_handler.setFormatter(logging.Formatter(log_format, datefmt=date_format))
        logging.getLogger().addHandler(file_handler)

    logger = logging.getLogger(__name__)
    logger.info("Starting Mi News pipeline")

    crew_instance = MiNewsCrew()
    result = crew_instance.crew().kickoff()
    print(result.raw)


if __name__ == "__main__":
    main()
