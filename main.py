"""Entry point for Mi News pipeline."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from dotenv import load_dotenv

from src.crew import MiNewsCrew


def main() -> None:
    """Run the Mi News CrewAI pipeline."""
    env_path = Path(__file__).parent / ".env"
    load_dotenv(env_path)

    logging.basicConfig(
        level=os.environ.get("CREWAI_LOGGING_LEVEL", "INFO"),
        format="[%(asctime)s] %(levelname)s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    logger = logging.getLogger(__name__)
    logger.info("Starting Mi News pipeline")

    crew_instance = MiNewsCrew()
    result = crew_instance.crew().kickoff()
    print(result.raw)


if __name__ == "__main__":
    main()
