"""YouTube RSS feed extraction tool."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

import requests

YOUTUBE_FEED_URL = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
YOUTUBE_NS = {"atom": "http://www.w3.org/2005/Atom", "media": "http://search.yahoo.com/mrss/"}


@dataclass(frozen=True)
class YouTubeVideo:
    """Represents a single YouTube video from an RSS feed."""

    title: str
    channel: str
    url: str
    published: str
    description: str


def fetch_youtube_feed(channel_id: str, channel_name: str = "") -> list[YouTubeVideo]:
    """Fetch and parse the RSS feed for a YouTube channel.

    Args:
        channel_id: The YouTube channel ID.
        channel_name: Optional display name for the channel.

    Returns:
        List of YouTubeVideo items found in the feed.
    """
    url = YOUTUBE_FEED_URL.format(channel_id=channel_id)
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return parse_youtube_feed(response.text, channel_name=channel_name or channel_id)


def parse_youtube_feed(xml_content: str, channel_name: str = "") -> list[YouTubeVideo]:
    """Parse YouTube RSS XML content into video dataclass instances.

    Args:
        xml_content: Raw XML string from YouTube RSS feed.
        channel_name: Display name for the channel.

    Returns:
        List of YouTubeVideo items.
    """
    root = ET.fromstring(xml_content)
    videos: list[YouTubeVideo] = []

    for entry in root.findall("atom:entry", YOUTUBE_NS):
        title_el = entry.find("atom:title", YOUTUBE_NS)
        link_el = entry.find("atom:link", YOUTUBE_NS)
        published_el = entry.find("atom:published", YOUTUBE_NS)
        desc_el = entry.find("media:group/media:description", YOUTUBE_NS)

        if title_el is None or link_el is None:
            continue

        title = title_el.text or ""
        link = link_el.get("href", "")
        published = published_el.text if published_el is not None else ""
        description = desc_el.text if desc_el is not None else ""

        videos.append(
            YouTubeVideo(
                title=title.strip(),
                channel=channel_name,
                url=link.strip(),
                published=published.strip(),
                description=description.strip(),
            )
        )

    return videos


def fetch_all_channels(channels: list[dict[str, str]]) -> list[YouTubeVideo]:
    """Fetch videos from multiple YouTube channels.

    Args:
        channels: List of dicts with 'name' and 'channel_id' keys.

    Returns:
        Combined list of YouTubeVideo items from all channels.
    """
    all_videos: list[YouTubeVideo] = []
    for channel in channels:
        name = channel.get("name", "")
        channel_id = channel.get("channel_id", "")
        if channel_id:
            videos = fetch_youtube_feed(channel_id, channel_name=name)
            all_videos.extend(videos)
    return all_videos
