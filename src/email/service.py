"""
Email service for sending approval notifications via SMTP.
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, Optional
from loguru import logger
from email_validator import validate_email, EmailNotValidError

from src.email.templates import create_approval_email_html, create_approval_email_text


class EmailService:
    """Service for sending email notifications."""

    def __init__(self):
        """Initialize email service with configuration from environment variables."""
        self.smtp_server = os.getenv("SMTP_SERVER", "").strip()
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_username = os.getenv("SMTP_USERNAME", "").strip()
        self.smtp_password = os.getenv("SMTP_PASSWORD", "").strip()
        self.smtp_use_tls = os.getenv("SMTP_USE_TLS", "true").lower() == "true"
        self.approval_email = os.getenv("APPROVAL_EMAIL", "").strip()
        self.email_from_name = os.getenv("EMAIL_FROM_NAME", "PR Agent System").strip()

        # Validate configuration
        if not self.smtp_server:
            logger.warning("SMTP_SERVER not configured - email notifications disabled")
        if not self.smtp_username:
            logger.warning("SMTP_USERNAME not configured - email notifications disabled")
        if not self.smtp_password:
            logger.warning("SMTP_PASSWORD not configured - email notifications disabled")
        if not self.approval_email:
            logger.warning("APPROVAL_EMAIL not configured - email notifications disabled")

    def is_configured(self) -> bool:
        """
        Check if email service is properly configured.

        Returns:
            True if all required settings are present
        """
        return all([
            self.smtp_server,
            self.smtp_username,
            self.smtp_password,
            self.approval_email
        ])

    def _validate_email_address(self, email: str) -> bool:
        """
        Validate an email address.

        Args:
            email: Email address to validate

        Returns:
            True if valid, False otherwise
        """
        try:
            validate_email(email)
            return True
        except EmailNotValidError:
            logger.error(f"Invalid email address: {email}")
            return False

    def send_approval_email(self, pr_details: Dict[str, Any]) -> bool:
        """
        Send approval email notification for a PR.

        Args:
            pr_details: PR record dictionary with all details

        Returns:
            True if email sent successfully, False otherwise
        """
        if not self.is_configured():
            logger.warning("Email service not configured - skipping email notification")
            return False

        # Validate recipient email
        if not self._validate_email_address(self.approval_email):
            logger.error(f"Cannot send email - invalid approval email address: {self.approval_email}")
            return False

        # Validate sender email
        if not self._validate_email_address(self.smtp_username):
            logger.error(f"Cannot send email - invalid sender email address: {self.smtp_username}")
            return False

        try:
            pr_number = pr_details.get('PRNumber', 'N/A')

            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"Purchase Requisition Approval Request - {pr_number}"
            msg['From'] = f"{self.email_from_name} <{self.smtp_username}>"
            msg['To'] = self.approval_email

            # Create HTML and text versions
            html_body = create_approval_email_html(pr_details)
            text_body = create_approval_email_text(pr_details)

            # Attach both versions
            part_text = MIMEText(text_body, 'plain')
            part_html = MIMEText(html_body, 'html')

            msg.attach(part_text)
            msg.attach(part_html)

            # Send email via SMTP
            logger.info(f"Sending approval email for {pr_number} to {self.approval_email}")

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.smtp_use_tls:
                    server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)

            logger.info(f"Successfully sent approval email for {pr_number}")
            return True

        except smtplib.SMTPException as e:
            logger.error(f"SMTP error sending approval email: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending approval email: {e}", exc_info=True)
            return False

    def _create_html_email_body(self, pr_details: Dict[str, Any]) -> str:
        """
        Create HTML email body (delegates to template function).

        Args:
            pr_details: PR record dictionary

        Returns:
            HTML email body
        """
        return create_approval_email_html(pr_details)

    def _create_text_email_body(self, pr_details: Dict[str, Any]) -> str:
        """
        Create plain text email body (delegates to template function).

        Args:
            pr_details: PR record dictionary

        Returns:
            Plain text email body
        """
        return create_approval_email_text(pr_details)

