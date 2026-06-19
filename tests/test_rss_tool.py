"""Tests for RSS feed tool."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from mynews.tools.rss_tool import (
    RSSItem,
    fetch_rss_feed,
    parse_rss_feed,
    fetch_all_feeds,
)


class TestRSSItem:
    """Tests for RSSItem dataclass."""

    def test_creation(self) -> None:
        item = RSSItem(
            title="Test Title",
            source="Test Source",
            url="https://example.com/article",
            published="2026-06-19",
            description="A test description.",
        )
        assert item.title == "Test Title"
        assert item.source == "Test Source"

    def test_is_frozen(self) -> None:
        item = RSSItem("T", "S", "U", "P", "D")
        with pytest.raises(AttributeError):
            item.title = "Changed"  # type: ignore[misc]


class TestParseRSSFeed:
    """Tests for parse_rss_feed."""

    def _make_feed(self, entries: list[dict]) -> MagicMock:
        feed = MagicMock()
        feed.get.return_value = entries
        return feed

    def test_parses_entries(self) -> None:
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
        items = parse_rss_feed(feed, source_name="Test Source")
        assert len(items) == 2
        assert items[0].title == "Article 1"
        assert items[0].source == "Test Source"
        assert items[1].published == "2026-06-18"

    def test_empty_feed(self) -> None:
        feed = self._make_feed([])
        items = parse_rss_feed(feed, source_name="Empty")
        assert items == []

    def test_strips_whitespace(self) -> None:
        feed = self._make_feed([
            {
                "title": "  Spaced  ",
                "link": "  https://example.com  ",
                "published": "  2026-06-19  ",
                "summary": "  Spaced summary  ",
            },
        ])
        items = parse_rss_feed(feed, source_name="Test")
        assert items[0].title == "Spaced"
        assert items[0].url == "https://example.com"


class TestFetchRSSFeed:
    """Tests for fetch_rss_feed with mocked feedparser."""

    @patch("mynews.tools.rss_tool.feedparser.parse")
    def test_successful_fetch(self, mock_parse: MagicMock) -> None:
        mock_feed = MagicMock()
        mock_feed.get.return_value = [
            {"title": "Test", "link": "https://example.com", "published": "2026-06-19", "summary": "Desc"},
        ]
        mock_parse.return_value = mock_feed

        items = fetch_rss_feed("https://example.com/feed", source_name="Test")
        assert len(items) == 1
        mock_parse.assert_called_once_with("https://example.com/feed")


class TestFetchAllFeeds:
    """Tests for fetch_all_feeds."""

    @patch("mynews.tools.rss_tool.fetch_rss_feed")
    def test_aggregates_feeds(self, mock_fetch: MagicMock) -> None:
        mock_fetch.return_value = [
            RSSItem("T", "S", "U", "P", "D"),
        ]
        feeds = [
            {"name": "Feed1", "url": "https://example.com/feed1"},
            {"name": "Feed2", "url": "https://example.com/feed2"},
        ]
        result = fetch_all_feeds(feeds)
        assert len(result) == 2
        assert mock_fetch.call_count == 2

    def test_skips_empty_url(self) -> None:
        result = fetch_all_feeds([{"name": "Empty", "url": ""}])
        assert result == []
