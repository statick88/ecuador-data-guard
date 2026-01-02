"""
Notifications API Endpoints.

This module contains endpoints for managing notifications and alerts.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field, EmailStr
import structlog


from ...modules.notifications import EmailService, EmailTemplate, EmailPriority
from ..deps import get_current_user, require_company_admin


logger = structlog.get_logger(__name__)

router = APIRouter()


# Request/Response Models
class NotificationPreferences(BaseModel):
    """User notification preferences."""
    email_enabled: bool = True
    gap_analysis_alerts: bool = True
    arco_alerts: bool = True
    dpd_reminders: bool = True
    breach_alerts: bool = True
    weekly_reports: bool = False
    monthly_reports: bool = True
    critical_only: bool = False


class NotificationPreferencesUpdate(BaseModel):
    """Notification preferences update request."""
    preferences: NotificationPreferences


class NotificationResponse(BaseModel):
    """Notification response model."""
    id: str
    type: str
    title: str
    message: str
    priority: str
    read: bool
    created_at: str
    action_url: Optional[str] = None


# Endpoints
@router.get("", tags=["Notificaciones"])
async def list_notifications(
    current_user: dict = Depends(get_current_user),
    company_id: str = Query(..., description="Company ID"),
    unread_only: bool = Query(False, description="Filter unread only"),
    notification_type: Optional[str] = Query(None, description="Filter by type"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
) -> dict:
    """
    List notifications for the user/company.
    """
    # In production, fetch from database
    
    return {
        "notifications": [
            {
                "id": "notif-123",
                "type": "warning",
                "title": "Plazo DPD próximo a vencer",
                "message": "Faltan 30 días para el registro del DPD",
                "priority": "high",
                "read": False,
                "created_at": "2025-01-01T12:00:00Z",
                "action_url": "/settings/dpd",
            }
        ],
        "total": 1,
        "unread_count": 1,
        "page": page,
        "per_page": per_page,
    }


@router.get("/{notification_id}", response_model=NotificationResponse, tags=["Notificaciones"])
async def get_notification(
    notification_id: str,
    current_user: dict = Depends(get_current_user),
) -> NotificationResponse:
    """
    Get a specific notification.
    """
    # In production, fetch from database
    
    return NotificationResponse(
        id=notification_id,
        type="warning",
        title="Plazo DPD próximo a vencer",
        message="Faltan 30 días para el registro del DPD",
        priority="high",
        read=False,
        created_at="2025-01-01T12:00:00Z",
        action_url="/settings/dpd",
    )


@router.put("/{notification_id}/read", tags=["Notificaciones"])
async def mark_notification_read(
    notification_id: str,
    current_user: dict = Depends(get_current_user),
) -> dict:
    """
    Mark a notification as read.
    """
    # In production, update in database
    
    return {
        "notification_id": notification_id,
        "read": True,
        "message": "Notificación marcada como leída",
    }


@router.put("/read-all", tags=["Notificaciones"])
async def mark_all_notifications_read(
    current_user: dict = Depends(get_current_user),
    company_id: str = Query(..., description="Company ID"),
) -> dict:
    """
    Mark all notifications as read.
    """
    # In production, update in database
    
    return {
        "marked_count": 5,
        "message": "Todas las notificaciones marcadas como leídas",
    }


@router.delete("/{notification_id}", tags=["Notificaciones"])
async def delete_notification(
    notification_id: str,
    current_user: dict = Depends(get_current_user),
) -> dict:
    """
    Delete a notification.
    """
    # In production, delete from database
    
    return {
        "notification_id": notification_id,
        "message": "Notificación eliminada",
    }


# Preferences Endpoints
@router.get("/preferences", tags=["Preferencias"])
async def get_notification_preferences(
    current_user: dict = Depends(get_current_user),
) -> NotificationPreferences:
    """
    Get notification preferences for current user.
    """
    # In production, fetch from database
    
    return NotificationPreferences(
        email_enabled=True,
        gap_analysis_alerts=True,
        arco_alerts=True,
        dpd_reminders=True,
        breach_alerts=True,
        weekly_reports=False,
        monthly_reports=True,
        critical_only=False,
    )


@router.put("/preferences", tags=["Preferencias"])
async def update_notification_preferences(
    preferences: NotificationPreferencesUpdate,
    current_user: dict = Depends(get_current_user),
) -> dict:
    """
    Update notification preferences.
    """
    logger.info(
        "Updating notification preferences",
        user_id=current_user.get("id"),
        preferences=preferences.preferences.model_dump(),
    )
    
    # In production, update in database
    
    return {
        "message": "Preferencias actualizadas exitosamente",
        "preferences": preferences.preferences.model_dump(),
    }


# Reminder Rules Endpoints
@router.get("/reminder-rules", tags=["Recordatorios"])
async def get_reminder_rules(
    current_user: dict = Depends(get_current_user),
    company_id: str = Query(..., description="Company ID"),
) -> dict:
    """
    Get reminder rules for the company.
    """
    # In production, fetch from database
    
    return {
        "rules": [
            {
                "id": "rule-123",
                "type": "deadline",
                "entity_type": "dpd",
                "entity_id": "dpd-registration",
                "days_before": 30,
                "enabled": True,
            },
            {
                "id": "rule-124",
                "type": "deadline",
                "entity_type": "arco",
                "entity_id": "arco-deadline",
                "days_before": 5,
                "enabled": True,
            },
        ],
    }


@router.post("/reminder-rules", tags=["Recordatorios"])
async def create_reminder_rule(
    rule_data: dict,
    current_user: dict = Depends(require_company_admin),
    company_id: str = Query(..., description="Company ID"),
) -> dict:
    """
    Create a new reminder rule.
    """
    logger.info(
        "Creating reminder rule",
        company_id=company_id,
        rule=rule_data,
    )
    
    # In production, save to database
    
    return {
        "rule_id": "rule-new",
        "message": "Regla de recordatorio creada",
    }


@router.delete("/reminder-rules/{rule_id}", tags=["Recordatorios"])
async def delete_reminder_rule(
    rule_id: str,
    current_user: dict = Depends(require_company_admin),
    company_id: str = Query(..., description="Company ID"),
) -> dict:
    """
    Delete a reminder rule.
    """
    # In production, delete from database
    
    return {
        "rule_id": rule_id,
        "message": "Regla de recordatorio eliminada",
    }


# Email Test Endpoint
@router.post("/test-email", tags=["Configuración"])
async def test_email_configuration(
    current_user: dict = Depends(require_company_admin),
) -> dict:
    """
    Test email configuration by sending a test email.
    """
    # In production, send test email
    
    service = EmailService()
    success, message = service.test_connection()
    
    return {
        "connection_success": success,
        "connection_message": message,
    }


# DPD Reminder Test Endpoint
@router.post("/test-dpd-reminder", tags=["Configuración"])
async def test_dpd_reminder(
    test_email: str = Query(..., description="Email to send test reminder"),
    current_user: dict = Depends(require_company_admin),
) -> dict:
    """
    Send a test DPD reminder email.
    """
    service = EmailService()
    
    result = await service.send_dpd_reminder(
        to_email=test_email,
        to_name="Usuario de Prueba",
        company_name="Empresa de Prueba",
        dpd_status="Pendiente",
        days_remaining=30,
        action_required=True,
    )
    
    return {
        "sent": result.success,
        "message_id": result.message_id,
        "error": result.error,
    }
