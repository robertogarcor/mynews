"""Tests for RSS feed tool."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from src.tools.rss_tool import fetch_rss_feed, _parse_rss_feed


class TestParseRSSFeed:
    def _make_feed(self, entries: list[dict]) -> MagicMock:
        feed = MagicMock()
        feed.get.return_value = entries
        return feed

    def test_parses_entries(self):
        feed = self._make_feed([
            {
                "title": "Article 1",
                "link": "https://example.com/1",
                "published": "2026-06-19",
                "summary": "Summary 1",
            },
            {
                "title": "Article 2",
                "link": "https://example.com/2",
                "updated": "2026-06-18",
                "description": "Desc 2",
            },
        ])
        items = _parse_rss_feed(feed, source_name="Test Source")
        assert len(items) == 2
        assert items[0]["title"] == "Article 1"
        assert items[0]["source"] == "Test Source"
        assert items[1]["published"] == "2026-06-18"

    def test_empty_feed(self):
        feed = self._make_feed([])
        items = _parse_rss_feed(feed, source_name="Empty")
        assert items == []


class TestFetchRSSFeed:
    @patch("src.tools.rss_tool.feedparser.parse")
    def test_successful_fetch(self, mock_parse):
        mock_feed = MagicMock()
        mock_feed.get.return_value = [
            {"title": "Test", "link": "https://example.com", "published": "2026-06-19", "summary": "Desc"},
        ]
        mock_parse.return_value = mock_feed

        items = fetch_rss_feed.run("https://example.com/feed", source_name="Test")
        assert len(items) == 1
        mock_parse.assert_called_once_with("https://example.com/feed")

    @patch("src.tools.rss_tool.feedparser.parse")
    def test_bozo_feed_returns_empty(self, mock_parse):
        mock_feed = MagicMock()
        mock_feed.bozo = True
        mock_feed.bozo_exception = "Invalid feed"
        mock_feed.entries = []
        mock_parse.return_value = mock_feed

        items = fetch_rss_feed.run("https://example.com/invalid", source_name="Invalid")
        assert items == []

    @patch("src.tools.rss_tool.feedparser.parse")
    def test_empty_entries_returns_empty(self, mock_parse):
        mock_feed = MagicMock()
        mock_feed.bozo = False
        mock_feed.entries = []
        mock_parse.return_value = mock_feed

        items = fetch_rss_feed.run("https://example.com/empty", source_name="Empty")
        assert items == []
