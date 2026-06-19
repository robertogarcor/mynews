"""Email delivery tool using smtplib."""

from __future__ import annotations

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def get_smtp_config() -> dict[str, str]:
    """Load SMTP configuration from environment variables.

    Returns:
        Dict with smtp_host, smtp_port, email_user, email_pass, recipient_email.

    Raises:
        ValueError: If any required env var is missing.
    """
    required = ["SMTP_HOST", "SMTP_PORT", "EMAIL_USER", "EMAIL_PASS", "RECIPIENT_EMAIL"]
    config: dict[str, str] = {}
    for key in required:
        value = os.environ.get(key)
        if not value:
            raise ValueError(f"Missing required environment variable: {key}")
        config[key] = value
    return config


def build_email(
    subject: str,
    body: str,
    sender: str,
    recipient: str,
    is_html: bool = False,
) -> MIMEMultipart:
    """Build a MIME email message.

    Args:
        subject: Email subject line.
        body: Email body content.
        sender: Sender email address.
        recipient: Recipient email address.
        is_html: Whether the body is HTML (default: plain text).

    Returns:
        MIMEMultipart email message ready to send.
    """
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient

    content_type = "html" if is_html else "plain"
    msg.attach(MIMEText(body, content_type, "utf-8"))

    return msg


def send_email(
    subject: str,
    body: str,
    is_html: bool = False,
    config: dict[str, str] | None = None,
) -> dict[str, str]:
    """Send an email via SMTP.

    Args:
        subject: Email subject line.
        body: Email body content.
        is_html: Whether the body is HTML.
        config: Optional SMTP config dict. If None, loads from env.

    Returns:
        Dict with status, recipient, and subject on success.

    Raises:
        ValueError: If config is invalid.
        smtplib.SMTPException: If sending fails.
    """
    if config is None:
        config = get_smtp_config()

    sender = config["EMAIL_USER"]
    recipient = config["RECIPIENT_EMAIL"]
    host = config["SMTP_HOST"]
    port = int(config["SMTP_PORT"])
    password = config["EMAIL_PASS"]

    msg = build_email(subject, body, sender, recipient, is_html=is_html)

    with smtplib.SMTP(host, port) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(sender, password)
        server.sendmail(sender, [recipient], msg.as_string())

    return {
        "status": "sent",
        "recipient": recipient,
        "subject": subject,
    }
