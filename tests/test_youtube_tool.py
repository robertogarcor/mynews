"""Tests for YouTube RSS feed tool."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
import requests

from src.tools.youtube_tool import fetch_youtube_feed, _parse_youtube_feed

SAMPLE_YOUTUBE_XML = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015"
      xmlns:media="http://search.yahoo.com/mrss/"
      xmlns="http://www.w3.org/2005/Atom">
  <title>Test Channel</title>
  <entry>
    <title>AI News Video Title</title>
    <link rel="alternate" href="https://www.youtube.com/watch?v=abc123"/>
    <published>2026-06-19T12:00:00+00:00</published>
    <media:group>
      <media:description>This is a test video description about AI.</media:description>
    </media:group>
  </entry>
  <entry>
    <title>Another AI Video</title>
    <link rel="alternate" href="https://www.youtube.com/watch?v=def456"/>
    <published>2026-06-18T10:00:00+00:00</published>
    <media:group>
      <media:description>Another test video about machine learning.</media:description>
    </media:group>
  </entry>
</feed>
"""


class TestParseYouTubeFeed:
    def test_parses_entries(self):
        videos = _parse_youtube_feed(SAMPLE_YOUTUBE_XML, channel_name="Test Channel")
        assert len(videos) == 2

    def test_video_fields(self):
        videos = _parse_youtube_feed(SAMPLE_YOUTUBE_XML, channel_name="Test Channel")
        first = videos[0]
        assert first["title"] == "AI News Video Title"
        assert first["channel"] == "Test Channel"
        assert "abc123" in first["url"]
        assert first["description"] == "This is a test video description about AI."

    def test_empty_feed(self):
        empty_xml = """<?xml version="1.0" encoding="UTF-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom"><title>Empty</title></feed>"""
        videos = _parse_youtube_feed(empty_xml, channel_name="Empty")
        assert videos == []


class TestFetchYouTubeFeed:
    @patch("src.tools.youtube_tool.requests.get")
    def test_successful_fetch(self, mock_get):
        mock_response = MagicMock()
        mock_response.text = SAMPLE_YOUTUBE_XML
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        videos = fetch_youtube_feed.run("UC123", channel_name="Test")
        assert len(videos) == 2
        mock_get.assert_called_once()

    @patch("src.tools.youtube_tool.requests.get")
    def test_passes_correct_url(self, mock_get):
        mock_response = MagicMock()
        mock_response.text = SAMPLE_YOUTUBE_XML
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        fetch_youtube_feed.run("UC_ABC")
        called_url = mock_get.call_args[0][0]
        assert "channel_id=UC_ABC" in called_url

    @patch("src.tools.youtube_tool._fetch_with_retry")
    def test_http_404_returns_empty(self, mock_fetch):
        mock_fetch.side_effect = requests.HTTPError("404 Not Found")
        videos = fetch_youtube_feed.run("UC_NOT_FOUND", channel_name="NotFound")
        assert videos == []

    @patch("src.tools.youtube_tool._fetch_with_retry")
    def test_connection_error_returns_empty(self, mock_fetch):
        mock_fetch.side_effect = requests.ConnectionError("Connection refused")
        videos = fetch_youtube_feed.run("UC_ERROR", channel_name="Error")
        assert videos == []

    @patch("src.tools.youtube_tool._fetch_with_retry")
    def test_timeout_returns_empty(self, mock_fetch):
        mock_fetch.side_effect = requests.Timeout("Request timed out")
        videos = fetch_youtube_feed.run("UC_TIMEOUT", channel_name="Timeout")
        assert videos == []

    @patch("src.tools.youtube_tool._fetch_with_retry")
    def test_malformed_xml_returns_empty(self, mock_fetch):
        mock_response = MagicMock()
        mock_response.text = "This is not valid XML"
        mock_fetch.return_value = mock_response
        videos = fetch_youtube_feed.run("UC_BAD_XML", channel_name="BadXML")
        assert videos == []
