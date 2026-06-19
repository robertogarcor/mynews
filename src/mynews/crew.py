"""CrewAI crew definition for Mi News pipeline."""

from __future__ import annotations

import yaml
from pathlib import Path

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

CONFIG_DIR = Path(__file__).parent / "config"


def load_yaml(filename: str) -> dict:
    """Load a YAML config file from the config directory.

    Args:
        filename: Name of the YAML file.

    Returns:
        Parsed YAML content as dict.
    """
    filepath = CONFIG_DIR / filename
    with open(filepath, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


@CrewBase
class MiNewsCrew:
    """CrewAI crew for AI news extraction, processing, and delivery."""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def extractor(self) -> Agent:
        """Create the extractor agent."""
        return Agent(
            config=self.agents_config["extractor"],
            verbose=True,
        )

    @agent
    def processor(self) -> Agent:
        """Create the processor agent."""
        return Agent(
            config=self.agents_config["processor"],
            verbose=True,
        )

    @agent
    def deliver(self) -> Agent:
        """Create the deliver agent."""
        return Agent(
            config=self.agents_config["deliver"],
            verbose=True,
        )

    @task
    def extract_task(self) -> Task:
        """Create the extraction task."""
        return Task(
            config=self.tasks_config["extract_task"],
        )

    @task
    def process_task(self) -> Task:
        """Create the processing task."""
        return Task(
            config=self.tasks_config["process_task"],
        )

    @task
    def deliver_task(self) -> Task:
        """Create the delivery task."""
        return Task(
            config=self.tasks_config["deliver_task"],
        )

    @crew
    def crew(self) -> Crew:
        """Assemble and return the crew."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
