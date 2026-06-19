"""RSS feed parsing tool."""

from __future__ import annotations

from dataclasses import dataclass

import feedparser


@dataclass(frozen=True)
class RSSItem:
    """Represents a single RSS feed entry."""

    title: str
    source: str
    url: str
    published: str
    description: str


def fetch_rss_feed(feed_url: str, source_name: str = "") -> list[RSSItem]:
    """Fetch and parse an RSS feed.

    Args:
        feed_url: URL of the RSS feed.
        source_name: Optional display name for the source.

    Returns:
        List of RSSItem entries from the feed.
    """
    feed = feedparser.parse(feed_url)
    return parse_rss_feed(feed, source_name=source_name or feed_url)


def parse_rss_feed(feed: feedparser.FeedParserDict, source_name: str = "") -> list[RSSItem]:
    """Parse a feedparser feed into RSSItem dataclass instances.

    Args:
        feed: Parsed feed from feedparser.
        source_name: Display name for the source.

    Returns:
        List of RSSItem entries.
    """
    items: list[RSSItem] = []
    for entry in feed.get("entries", []):
        title = entry.get("title", "")
        link = entry.get("link", "")
        published = entry.get("published", entry.get("updated", ""))
        description = entry.get("summary", entry.get("description", ""))

        items.append(
            RSSItem(
                title=title.strip(),
                source=source_name,
                url=link.strip(),
                published=published.strip(),
                description=description.strip(),
            )
        )
    return items


def fetch_all_feeds(feeds: list[dict[str, str]]) -> list[RSSItem]:
    """Fetch items from multiple RSS feeds.

    Args:
        feeds: List of dicts with 'name' and 'url' keys.

    Returns:
        Combined list of RSSItem entries from all feeds.
    """
    all_items: list[RSSItem] = []
    for feed_config in feeds:
        name = feed_config.get("name", "")
        url = feed_config.get("url", "")
        if url:
            items = fetch_rss_feed(url, source_name=name)
            all_items.extend(items)
    return all_items
