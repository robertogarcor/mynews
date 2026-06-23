"""YouTube RSS feed extraction tool."""

from __future__ import annotations

import logging
import os
import xml.etree.ElementTree as ET

import requests
from crewai.tools import tool
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger(__name__)

YOUTUBE_FEED_URL = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
YOUTUBE_NS = {"atom": "http://www.w3.org/2005/Atom", "media": "http://search.yahoo.com/mrss/"}


def _parse_youtube_feed(xml_content: str, channel_name: str = "") -> list[dict]:
    root = ET.fromstring(xml_content)
    videos: list[dict] = []

    for entry in root.findall("atom:entry", YOUTUBE_NS):
        title_el = entry.find("atom:title", YOUTUBE_NS)
        link_el = entry.find("atom:link", YOUTUBE_NS)
        published_el = entry.find("atom:published", YOUTUBE_NS)
        desc_el = entry.find("media:group/media:description", YOUTUBE_NS)

        if title_el is None or link_el is None:
            continue

        videos.append({
            "title": (title_el.text or "").strip(),
            "channel": channel_name,
            "url": (link_el.get("href") or "").strip(),
            "published": (published_el.text or "").strip() if published_el is not None else "",
            "description": (desc_el.text or "").strip() if desc_el is not None else "",
        })

    return videos


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    retry=retry_if_exception_type((requests.ConnectionError, requests.Timeout)),
    reraise=True,
)
def _fetch_with_retry(url: str, timeout: int) -> requests.Response:
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return response


@tool
def fetch_youtube_feed(channel_id: str, channel_name: str = "") -> list[dict]:
    """Fetch and parse the RSS feed for a YouTube channel.

    Args:
        channel_id: The YouTube channel ID.
        channel_name: Optional display name for the channel.

    Returns:
        List of dicts with title, channel, url, published, description.
    """
    url = YOUTUBE_FEED_URL.format(channel_id=channel_id)
    timeout = int(os.environ.get("YOUTUBE_TIMEOUT", "30"))
    name = channel_name or channel_id

    try:
        logger.info("Fetching YouTube feed for %s", name)
        response = _fetch_with_retry(url, timeout)
        videos = _parse_youtube_feed(response.text, channel_name=name)
        logger.info("Found %d videos for %s", len(videos), name)
        return videos
    except requests.HTTPError as e:
        logger.error("HTTP error fetching YouTube feed for %s: %s", name, e)
        return []
    except ET.ParseError as e:
        logger.error("XML parse error for YouTube feed %s: %s", name, e)
        return []
    except Exception as e:
        logger.error("Unexpected error fetching YouTube feed for %s: %s", name, e)
        return []
