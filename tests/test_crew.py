"""Tests for CrewAI crew configuration."""

from __future__ import annotations

import yaml
from pathlib import Path

import pytest

from mynews.crew import load_yaml

CONFIG_DIR = Path(__file__).parent.parent / "src" / "mynews" / "config"


class TestLoadYaml:
    """Tests for load_yaml helper."""

    def test_loads_agents_config(self) -> None:
        config = load_yaml("agents.yaml")
        assert "extractor" in config
        assert "processor" in config
        assert "deliver" in config

    def test_loads_tasks_config(self) -> None:
        config = load_yaml("tasks.yaml")
        assert "extract_task" in config
        assert "process_task" in config
        assert "deliver_task" in config

    def test_loads_sources_config(self) -> None:
        config = load_yaml("sources.yaml")
        assert "youtube_channels" in config
        assert "rss_feeds" in config

    def test_agent_has_required_fields(self) -> None:
        config = load_yaml("agents.yaml")
        for name in ["extractor", "processor", "deliver"]:
            agent = config[name]
            assert "role" in agent
            assert "goal" in agent
            assert "backstory" in agent

    def test_task_has_required_fields(self) -> None:
        config = load_yaml("tasks.yaml")
        for name in ["extract_task", "process_task", "deliver_task"]:
            task = config[name]
            assert "description" in task
            assert "expected_output" in task
            assert "agent" in task

    def test_tasks_reference_valid_agents(self) -> None:
        agents_config = load_yaml("agents.yaml")
        tasks_config = load_yaml("tasks.yaml")
        valid_agents = set(agents_config.keys())
        for task_def in tasks_config.values():
            assert task_def["agent"] in valid_agents


class TestSourcesConfig:
    """Tests for sources.yaml structure."""

    def test_youtube_channels_have_required_fields(self) -> None:
        config = load_yaml("sources.yaml")
        for ch in config["youtube_channels"]:
            assert "name" in ch
            assert "channel_id" in ch

    def test_rss_feeds_have_required_fields(self) -> None:
        config = load_yaml("sources.yaml")
        for feed in config["rss_feeds"]:
            assert "name" in feed
            assert "url" in feed

    def test_has_expected_youtube_channels(self) -> None:
        config = load_yaml("sources.yaml")
        names = [ch["name"] for ch in config["youtube_channels"]]
        assert "Two Minute Papers" in names
        assert "Matt Wolfe" in names

    def test_has_expected_rss_feeds(self) -> None:
        config = load_yaml("sources.yaml")
        names = [f["name"] for f in config["rss_feeds"]]
        assert "MarkTechPost" in names
        assert "Hugging Face Blog" in names
