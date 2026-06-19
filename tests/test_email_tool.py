"""Tests for email delivery tool."""

from __future__ import annotations

import os
from unittest.mock import MagicMock, patch

import pytest

from mynews.tools.email_tool import (
    build_email,
    get_smtp_config,
    send_email,
)


class TestGetSmtpConfig:
    """Tests for get_smtp_config."""

    def test_loads_from_env(self) -> None:
        env = {
            "SMTP_HOST": "smtp.gmail.com",
            "SMTP_PORT": "587",
            "EMAIL_USER": "test@gmail.com",
            "EMAIL_PASS": "password",
            "RECIPIENT_EMAIL": "dest@gmail.com",
        }
        with patch.dict(os.environ, env):
            config = get_smtp_config()
            assert config["SMTP_HOST"] == "smtp.gmail.com"
            assert config["SMTP_PORT"] == "587"

    def test_raises_on_missing_var(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="Missing required environment variable"):
                get_smtp_config()


class TestBuildEmail:
    """Tests for build_email."""

    def test_builds_plain_text(self) -> None:
        msg = build_email(
            subject="Test Subject",
            body="Hello World",
            sender="from@test.com",
            recipient="to@test.com",
        )
        assert msg["Subject"] == "Test Subject"
        assert msg["From"] == "from@test.com"
        assert msg["To"] == "to@test.com"
        payload = msg.get_payload()
        assert len(payload) == 1
        assert payload[0].get_content_type() == "text/plain"

    def test_builds_html(self) -> None:
        msg = build_email(
            subject="HTML Email",
            body="<h1>Hello</h1>",
            sender="from@test.com",
            recipient="to@test.com",
            is_html=True,
        )
        payload = msg.get_payload()
        assert payload[0].get_content_type() == "text/html"


class TestSendEmail:
    """Tests for send_email with mocked SMTP."""

    @patch("mynews.tools.email_tool.smtplib.SMTP")
    def test_sends_email(self, mock_smtp_class: MagicMock) -> None:
        mock_server = MagicMock()
        mock_smtp_class.return_value.__enter__ = MagicMock(return_value=mock_server)
        mock_smtp_class.return_value.__exit__ = MagicMock(return_value=False)

        config = {
            "SMTP_HOST": "smtp.test.com",
            "SMTP_PORT": "587",
            "EMAIL_USER": "sender@test.com",
            "EMAIL_PASS": "pass123",
            "RECIPIENT_EMAIL": "recipient@test.com",
        }

        result = send_email(
            subject="Test",
            body="Hello",
            config=config,
        )

        assert result["status"] == "sent"
        assert result["recipient"] == "recipient@test.com"
        mock_server.login.assert_called_once_with("sender@test.com", "pass123")
        mock_server.sendmail.assert_called_once()

    @patch("mynews.tools.email_tool.smtplib.SMTP")
    def test_uses_tls(self, mock_smtp_class: MagicMock) -> None:
        mock_server = MagicMock()
        mock_smtp_class.return_value.__enter__ = MagicMock(return_value=mock_server)
        mock_smtp_class.return_value.__exit__ = MagicMock(return_value=False)

        config = {
            "SMTP_HOST": "smtp.test.com",
            "SMTP_PORT": "587",
            "EMAIL_USER": "s@test.com",
            "EMAIL_PASS": "p",
            "RECIPIENT_EMAIL": "r@test.com",
        }

        send_email(subject="T", body="B", config=config)
        mock_server.starttls.assert_called_once()
