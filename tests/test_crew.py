"""Tests for CrewAI crew configuration."""

from __future__ import annotations

import os
from pathlib import Path
from unittest.mock import patch

import yaml

import pytest

from mynews.crew import MiNewsCrew, load_yaml

CONFIG_DIR = Path(__file__).parent.parent / "src" / "mynews" / "config"


class TestCrewStructure:
    """Tests for crew structure and configuration."""

    def test_agents_config_has_all_agents(self) -> None:
        config = load_yaml("agents.yaml")
        assert "extractor" in config
        assert "processor" in config
        assert "deliver" in config

    def test_tasks_config_has_all_tasks(self) -> None:
        config = load_yaml("tasks.yaml")
        assert "extract_task" in config
        assert "process_task" in config
        assert "deliver_task" in config

    def test_sources_config_has_required_keys(self) -> None:
        config = load_yaml("sources.yaml")
        assert "youtube_channels" in config
        assert "rss_feeds" in config
        for ch in config["youtube_channels"]:
            assert "name" in ch
            assert "channel_id" in ch
        for feed in config["rss_feeds"]:
            assert "name" in feed
            assert "url" in feed


class TestDeliverAgentTools:
    """Tests that the deliver agent has tools assigned."""

    _env = {
        "PROVIDER_API_KEY": "test-key",
        "PROVIDER_BASE_URL": "https://test.example.com/v1",
        "PROVIDER_MODEL_DELIVER": "test-model",
        "PROVIDER_MODEL_EXTRACTOR": "test-model",
        "PROVIDER_MODEL_PROCESSOR": "test-model",
    }

    @patch.dict(os.environ, _env)
    def test_deliver_agent_has_tools(self) -> None:
        crew_instance = MiNewsCrew()
        deliver_agent = crew_instance.deliver()
        assert len(deliver_agent.tools) > 0

    @patch.dict(os.environ, _env)
    def test_deliver_agent_has_send_newsletter_tool(self) -> None:
        crew_instance = MiNewsCrew()
        deliver_agent = crew_instance.deliver()
        tool_names = [t.name for t in deliver_agent.tools]
        assert "send_newsletter_email" in tool_names

    @patch.dict(os.environ, _env)
    def test_extractor_agent_has_tools(self) -> None:
        crew_instance = MiNewsCrew()
        extractor_agent = crew_instance.extractor()
        assert len(extractor_agent.tools) > 0
