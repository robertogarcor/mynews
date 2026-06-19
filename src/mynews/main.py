"""Entry point for Mi News pipeline."""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv

from mynews.crew import MiNewsCrew


def main() -> None:
    """Run the Mi News CrewAI pipeline."""
    env_path = Path(__file__).parent.parent.parent / ".env"
    load_dotenv(env_path)

    crew_instance = MiNewsCrew()
    result = crew_instance.crew().kickoff()
    print(result.raw)


if __name__ == "__main__":
    main()
