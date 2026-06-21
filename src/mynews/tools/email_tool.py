"""Email delivery tool using smtplib."""

from __future__ import annotations

import os
import smtplib
from datetime import date
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from crewai.tools import tool


def _get_smtp_config() -> dict[str, str]:
    required = ["SMTP_HOST", "SMTP_PORT", "EMAIL_USER", "EMAIL_PASS", "RECIPIENT_EMAIL"]
    config: dict[str, str] = {}
    for key in required:
        value = os.environ.get(key)
        if not value:
            raise ValueError(f"Missing required environment variable: {key}")
        config[key] = value
    return config


def _build_email(
    subject: str,
    body: str,
    sender: str,
    recipient: str,
    is_html: bool = False,
) -> MIMEMultipart:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient
    content_type = "html" if is_html else "plain"
    msg.attach(MIMEText(body, content_type, "utf-8"))
    return msg


def _send_email(
    subject: str,
    body: str,
    is_html: bool = False,
    config: dict[str, str] | None = None,
) -> dict[str, str]:
    if config is None:
        config = _get_smtp_config()

    sender = config["EMAIL_USER"]
    recipient = config["RECIPIENT_EMAIL"]
    host = config["SMTP_HOST"]
    port = int(config["SMTP_PORT"])
    password = config["EMAIL_PASS"]

    msg = _build_email(subject, body, sender, recipient, is_html=is_html)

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


@tool
def send_newsletter_email(newsletter_content: str) -> dict[str, str]:
    """Send the AI news newsletter via email.

    Args:
        newsletter_content: The full markdown content of the newsletter to send.

    Returns:
        Dict with status, recipient, and subject of the sent email.
    """
    subject = f"AI News — {date.today().isoformat()}"
    config = _get_smtp_config()
    return _send_email(subject=subject, body=newsletter_content, is_html=False, config=config)
