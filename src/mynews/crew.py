"""CrewAI crew definition for Mi News pipeline."""

from __future__ import annotations

import logging
import os

import yaml
from pathlib import Path

from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task

from mynews.tools.email_tool import send_newsletter_email
from mynews.tools.youtube_tool import fetch_youtube_feed
from mynews.tools.rss_tool import fetch_rss_feed

logger = logging.getLogger(__name__)

CONFIG_DIR = Path(__file__).parent / "config"


def load_yaml(filename: str) -> dict:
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
        config = dict(self.agents_config["extractor"])
        model = os.environ["PROVIDER_MODEL_EXTRACTOR"]
        api_key = os.environ["PROVIDER_API_KEY"]
        base_url = os.environ["PROVIDER_BASE_URL"]
        logger.info("Extractor agent using model: %s", model)
        config["llm"] = LLM(model=model, api_key=api_key, base_url=base_url)
        return Agent(
            config=config,
            tools=[fetch_youtube_feed, fetch_rss_feed],
            verbose=True,
        )

    @agent
    def processor(self) -> Agent:
        config = dict(self.agents_config["processor"])
        model = os.environ["PROVIDER_MODEL_PROCESSOR"]
        api_key = os.environ["PROVIDER_API_KEY"]
        base_url = os.environ["PROVIDER_BASE_URL"]
        logger.info("Processor agent using model: %s", model)
        config["llm"] = LLM(model=model, api_key=api_key, base_url=base_url)
        return Agent(config=config, verbose=True)

    @agent
    def deliver(self) -> Agent:
        config = dict(self.agents_config["deliver"])
        model = os.environ["PROVIDER_MODEL_DELIVER"]
        api_key = os.environ["PROVIDER_API_KEY"]
        base_url = os.environ["PROVIDER_BASE_URL"]
        logger.info("Deliver agent using model: %s", model)
        config["llm"] = LLM(model=model, api_key=api_key, base_url=base_url)
        return Agent(config=config, tools=[send_newsletter_email], verbose=True)

    @task
    def extract_task(self) -> Task:
        sources_config = load_yaml("sources.yaml")
        youtube_channels = sources_config.get("youtube_channels", [])
        rss_feeds = sources_config.get("rss_feeds", [])

        sources_context = (
            "## YouTube Channels to fetch:\n"
            + "\n".join(f"- {ch['name']} (channel_id: {ch['channel_id']})" for ch in youtube_channels)
            + "\n\n## RSS Feeds to fetch:\n"
            + "\n".join(f"- {f['name']} (url: {f['url']})" for f in rss_feeds)
        )

        task_config = dict(self.tasks_config["extract_task"])
        task_config["description"] = (
            task_config["description"]
            + "\n\n## Sources Configuration:\n"
            + sources_context
        )
        return Task(config=task_config)

    @task
    def process_task(self) -> Task:
        return Task(config=self.tasks_config["process_task"])

    @task
    def deliver_task(self) -> Task:
        return Task(config=self.tasks_config["deliver_task"])

    @crew
    def crew(self) -> Crew:
        logger.info("Crew assembled with %d agents", len(self.agents))
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
