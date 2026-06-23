"""Email delivery tool using smtplib."""

from __future__ import annotations

import logging
import os
import smtplib
from datetime import date
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from crewai.tools import tool
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger(__name__)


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
    recipients: list[str],
    is_html: bool = False,
) -> MIMEMultipart:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    content_type = "html" if is_html else "plain"
    msg.attach(MIMEText(body, content_type, "utf-8"))
    return msg


@retry(
    stop=stop_after_attempt(2),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((smtplib.SMTPException, ConnectionError, TimeoutError)),
    reraise=True,
)
def _send_email_with_retry(
    host: str,
    port: int,
    sender: str,
    password: str,
    msg: MIMEMultipart,
    recipients: list[str],
) -> None:
    timeout = int(os.environ.get("SMTP_TIMEOUT", "30"))
    with smtplib.SMTP(host, port, timeout=timeout) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(sender, password)
        server.sendmail(sender, recipients, msg.as_string())


def _send_email(
    subject: str,
    body: str,
    is_html: bool = False,
    config: dict[str, str] | None = None,
) -> dict[str, str]:
    if config is None:
        config = _get_smtp_config()

    sender = config["EMAIL_USER"]
    recipients = [
	email.strip()
	for email in config["RECIPIENT_EMAIL"].split(",")
    ]
    host = config["SMTP_HOST"]
    port = int(config["SMTP_PORT"])
    password = config["EMAIL_PASS"]

    msg = _build_email(subject, body, sender, recipients, is_html=is_html)

    try:
        logger.info("Sending email to %s", recipients)
        _send_email_with_retry(host, port, sender, password, msg, recipients)
        logger.info("Email sent successfully to %s", recipients)
        return {
            "status": "sent",
            "recipients": recipients,
            "subject": subject,
        }
    except smtplib.SMTPAuthenticationError as e:
        logger.error("SMTP authentication failed: %s", e)
        raise
    except smtplib.SMTPException as e:
        logger.error("SMTP error sending email: %s", e)
        raise
    except Exception as e:
        logger.error("Unexpected error sending email: %s", e)
        raise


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
