"""Tests for YouTube RSS feed tool."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from mynews.tools.youtube_tool import (
    YouTubeVideo,
    fetch_youtube_feed,
    parse_youtube_feed,
    fetch_all_channels,
)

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


class TestYouTubeVideo:
    """Tests for YouTubeVideo dataclass."""

    def test_creation(self) -> None:
        video = YouTubeVideo(
            title="Test",
            channel="Channel",
            url="https://youtube.com/watch?v=123",
            published="2026-06-19",
            description="Desc",
        )
        assert video.title == "Test"
        assert video.channel == "Channel"
        assert video.url == "https://youtube.com/watch?v=123"

    def test_is_frozen(self) -> None:
        video = YouTubeVideo("T", "C", "U", "P", "D")
        with pytest.raises(AttributeError):
            video.title = "Changed"  # type: ignore[misc]


class TestParseYouTubeFeed:
    """Tests for parse_youtube_feed."""

    def test_parses_entries(self) -> None:
        videos = parse_youtube_feed(SAMPLE_YOUTUBE_XML, channel_name="Test Channel")
        assert len(videos) == 2

    def test_video_fields(self) -> None:
        videos = parse_youtube_feed(SAMPLE_YOUTUBE_XML, channel_name="Test Channel")
        first = videos[0]
        assert first.title == "AI News Video Title"
        assert first.channel == "Test Channel"
        assert "abc123" in first.url
        assert first.description == "This is a test video description about AI."

    def test_empty_feed(self) -> None:
        empty_xml = """<?xml version="1.0" encoding="UTF-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom"><title>Empty</title></feed>"""
        videos = parse_youtube_feed(empty_xml, channel_name="Empty")
        assert videos == []

    def test_strips_whitespace(self) -> None:
        xml = """<?xml version="1.0" encoding="UTF-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom">
          <entry>
            <title>  Spaced Title  </title>
            <link rel="alternate" href="https://example.com"/>
            <published>  2026-06-19  </published>
            <media:group xmlns:media="http://search.yahoo.com/mrss/">
              <media:description>  Spaced desc  </media:description>
            </media:group>
          </entry>
        </feed>"""
        videos = parse_youtube_feed(xml, channel_name="Test")
        assert videos[0].title == "Spaced Title"
        assert videos[0].published == "2026-06-19"


class TestFetchYouTubeFeed:
    """Tests for fetch_youtube_feed with mocked HTTP."""

    @patch("mynews.tools.youtube_tool.requests.get")
    def test_successful_fetch(self, mock_get: MagicMock) -> None:
        mock_response = MagicMock()
        mock_response.text = SAMPLE_YOUTUBE_XML
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        videos = fetch_youtube_feed("UC123", channel_name="Test")
        assert len(videos) == 2
        mock_get.assert_called_once()

    @patch("mynews.tools.youtube_tool.requests.get")
    def test_passes_correct_url(self, mock_get: MagicMock) -> None:
        mock_response = MagicMock()
        mock_response.text = SAMPLE_YOUTUBE_XML
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        fetch_youtube_feed("UC_ABC")
        called_url = mock_get.call_args[0][0]
        assert "channel_id=UC_ABC" in called_url


class TestFetchAllChannels:
    """Tests for fetch_all_channels."""

    @patch("mynews.tools.youtube_tool.fetch_youtube_feed")
    def test_aggregates_channels(self, mock_fetch: MagicMock) -> None:
        mock_fetch.return_value = [
            YouTubeVideo("V1", "C1", "U1", "P1", "D1"),
        ]
        channels = [
            {"name": "Ch1", "channel_id": "UC1"},
            {"name": "Ch2", "channel_id": "UC2"},
        ]
        result = fetch_all_channels(channels)
        assert len(result) == 2
        assert mock_fetch.call_count == 2

    def test_skips_empty_channel_id(self) -> None:
        result = fetch_all_channels([{"name": "Empty", "channel_id": ""}])
        assert result == []
