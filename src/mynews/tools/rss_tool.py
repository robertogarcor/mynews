"""RSS feed parsing tool."""

from __future__ import annotations

from typing import Any

import feedparser
from crewai.tools import tool


def _parse_rss_feed(feed: Any, source_name: str = "") -> list[dict]:
    items: list[dict] = []
    for entry in feed.get("entries", []):
        items.append({
            "title": str(entry.get("title") or "").strip(),
            "source": source_name,
            "url": str(entry.get("link") or "").strip(),
            "published": str(entry.get("published") or entry.get("updated") or "").strip(),
            "description": str(entry.get("summary") or entry.get("description") or "").strip(),
        })
    return items


@tool
def fetch_rss_feed(feed_url: str, source_name: str = "") -> list[dict]:
    """Fetch and parse an RSS feed.

    Args:
        feed_url: URL of the RSS feed.
        source_name: Optional display name for the source.

    Returns:
        List of dicts with title, source, url, published, description.
    """
    feed = feedparser.parse(feed_url)
    return _parse_rss_feed(feed, source_name=source_name or feed_url)
