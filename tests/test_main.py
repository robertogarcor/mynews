"""Tests for main entry point."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest


class TestMain:
    """Tests for main.py."""

    @patch("mynews.main.load_dotenv")
    @patch("mynews.main.MiNewsCrew")
    def test_calls_crew_kickoff(self, mock_crew_class: MagicMock, mock_load_dotenv: MagicMock) -> None:
        from mynews.main import main

        mock_crew = MagicMock()
        mock_result = MagicMock()
        mock_result.raw = "Pipeline completed"
        mock_crew.crew.return_value.kickoff.return_value = mock_result
        mock_crew_class.return_value = mock_crew

        with patch("builtins.print") as mock_print:
            main()
            mock_print.assert_called_with("Pipeline completed")
            mock_crew_class.assert_called_once()
