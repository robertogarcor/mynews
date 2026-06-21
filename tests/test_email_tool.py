"""Tests for email delivery tool."""

from __future__ import annotations

import os
from unittest.mock import MagicMock, patch

import pytest

from mynews.tools.email_tool import send_newsletter_email, _get_smtp_config, _send_email


class TestGetSmtpConfig:
    def test_loads_from_env(self):
        env = {
            "SMTP_HOST": "smtp.gmail.com",
            "SMTP_PORT": "587",
            "EMAIL_USER": "test@gmail.com",
            "EMAIL_PASS": "password",
            "RECIPIENT_EMAIL": "dest@gmail.com",
        }
        with patch.dict(os.environ, env):
            config = _get_smtp_config()
            assert config["SMTP_HOST"] == "smtp.gmail.com"
            assert config["SMTP_PORT"] == "587"

    def test_raises_on_missing_var(self):
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="Missing required environment variable"):
                _get_smtp_config()


class TestSendEmail:
    @patch("mynews.tools.email_tool.smtplib.SMTP")
    def test_sends_email(self, mock_smtp_class):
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

        result = _send_email(subject="Test", body="Hello", config=config)

        assert result["status"] == "sent"
        assert result["recipient"] == "recipient@test.com"
        mock_server.login.assert_called_once_with("sender@test.com", "pass123")
        mock_server.sendmail.assert_called_once()
