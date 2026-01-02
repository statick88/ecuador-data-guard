"""
Notifications Module for LOPDP Compliance.

This module handles email notifications, reminders, and alerts
for data protection compliance.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from .email_service import (
    EmailService,
    EmailMessage,
    EmailResult,
    EmailTemplate,
    EmailPriority,
    SMTPSettings,
    quick_email_test,
)

__all__ = [
    "EmailService",
    "EmailMessage",
    "EmailResult",
    "EmailTemplate",
    "EmailPriority",
    "SMTPSettings",
    "quick_email_test",
]
