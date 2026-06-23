"""Tests for email delivery tool."""

from __future__ import annotations

import os
import smtplib
from unittest.mock import MagicMock, patch

import pytest

from src.tools.email_tool import send_newsletter_email, _get_smtp_config, _send_email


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
    @patch("src.tools.email_tool._send_email_with_retry")
    def test_sends_email(self, mock_send):
        config = {
            "SMTP_HOST": "smtp.test.com",
            "SMTP_PORT": "587",
            "EMAIL_USER": "sender@test.com",
            "EMAIL_PASS": "pass123",
            "RECIPIENT_EMAIL": "recipient@test.com",
        }

        result = _send_email(subject="Test", body="Hello", config=config)

        assert result["status"] == "sent"
        assert result["recipients"] == ["recipient@test.com"]
        mock_send.assert_called_once()

    @patch("src.tools.email_tool._send_email_with_retry")
    def test_smtp_auth_error_raises(self, mock_send):
        mock_send.side_effect = smtplib.SMTPAuthenticationError(535, b"Auth failed")

        config = {
            "SMTP_HOST": "smtp.test.com",
            "SMTP_PORT": "587",
            "EMAIL_USER": "sender@test.com",
            "EMAIL_PASS": "wrongpass",
            "RECIPIENT_EMAIL": "recipient@test.com",
        }

        with pytest.raises(smtplib.SMTPAuthenticationError):
            _send_email(subject="Test", body="Hello", config=config)

    @patch("src.tools.email_tool._send_email_with_retry")
    def test_smtp_exception_raises(self, mock_send):
        mock_send.side_effect = smtplib.SMTPException("Connection refused")

        config = {
            "SMTP_HOST": "smtp.test.com",
            "SMTP_PORT": "587",
            "EMAIL_USER": "sender@test.com",
            "EMAIL_PASS": "pass123",
            "RECIPIENT_EMAIL": "recipient@test.com",
        }

        with pytest.raises(smtplib.SMTPException):
            _send_email(subject="Test", body="Hello", config=config)
