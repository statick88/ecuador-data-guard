"""
Administration API Endpoints.

This module contains admin endpoints for system management.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field, EmailStr
import structlog


from ..deps import get_current_user, require_admin, require_dpd


logger = structlog.get_logger(__name__)

router = APIRouter()


# Request/Response Models
class CompanyStats(BaseModel):
    """Company statistics."""
    total_companies: int
    active_companies: int
    total_users: int
    total_gap_analyses: int
    total_arco_requests: int
    total_rat_registries: int


class SystemStats(BaseModel):
    """System-wide statistics."""
    total_companies: int
    active_users_30d: int
    analyses_completed_30d: int
    pending_arco_requests: int
    compliance_rate_avg: float
    storage_used_gb: float


class InviteUserRequest(BaseModel):
    """User invitation request."""
    email: EmailStr
    role: str = Field(..., description="EMPRESA_ADMIN, EMPRESA_USER, CONSULTOR")
    company_id: str


class UpdateUserRoleRequest(BaseModel):
    """User role update request."""
    user_id: str
    new_role: str


class UserResponse(BaseModel):
    """User response model."""
    id: str
    email: str
    role: str
    company_id: str
    is_active: bool
    created_at: str
    last_login: Optional[str] = None


class CompanyResponse(BaseModel):
    """Company response model."""
    id: str
    name: str
    ruc: str
    is_active: bool
    created_at: str
    users_count: int
    dpd_registered: bool
    rat_status: str


# Admin Endpoints (require ADMIN role)
@router.get("/companies", tags=["Administración"])
async def list_companies(
    current_user: dict = Depends(require_admin),
    is_active: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
) -> dict:
    """
    List all companies (ADMIN only).
    """
    # In production, fetch from database
    
    return {
        "companies": [
            {
                "id": "company-123",
                "name": "Empresa Ejemplo",
                "ruc": "1234567890001",
                "is_active": True,
                "created_at": "2025-01-01T12:00:00Z",
                "users_count": 5,
                "dpd_registered": True,
                "rat_status": "completed",
            }
        ],
        "total": 1,
        "page": page,
        "per_page": per_page,
    }


@router.get("/companies/{company_id}", response_model=CompanyResponse, tags=["Administración"])
async def get_company_details(
    company_id: str,
    current_user: dict = Depends(require_dpd),
) -> CompanyResponse:
    """
    Get company details (ADMIN/DPD only).
    """
    # In production, fetch from database
    
    return CompanyResponse(
        id=company_id,
        name="Empresa Ejemplo",
        ruc="1234567890001",
        is_active=True,
        created_at="2025-01-01T12:00:00Z",
        users_count=5,
        dpd_registered=True,
        rat_status="completed",
    )


@router.put("/companies/{company_id}/status", tags=["Administración"])
async def update_company_status(
    company_id: str,
    is_active: bool,
    current_user: dict = Depends(require_admin),
) -> dict:
    """
    Activate or deactivate a company (ADMIN only).
    """
    logger.info(
        "Updating company status",
        company_id=company_id,
        is_active=is_active,
    )
    
    # In production, update in database
    
    return {
        "company_id": company_id,
        "is_active": is_active,
        "message": "Estado de empresa actualizado",
    }


@router.get("/users", tags=["Administración"])
async def list_users(
    current_user: dict = Depends(require_admin),
    company_id: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
) -> dict:
    """
    List all users (ADMIN only).
    """
    # In production, fetch from database
    
    return {
        "users": [
            {
                "id": "user-123",
                "email": "admin@empresa.com",
                "role": "EMPRESA_ADMIN",
                "company_id": "company-123",
                "is_active": True,
                "created_at": "2025-01-01T12:00:00Z",
                "last_login": "2025-01-02T10:00:00Z",
            }
        ],
        "total": 1,
        "page": page,
        "per_page": per_page,
    }


@router.post("/users/invite", tags=["Administración"])
async def invite_user(
    request: InviteUserRequest,
    current_user: dict = Depends(require_dpd),
) -> dict:
    """
    Invite a new user to the platform.
    """
    logger.info(
        "Inviting user",
        email=request.email,
        role=request.role,
        company_id=request.company_id,
    )
    
    # In production:
    # 1. Validate role and company
    # 2. Create invitation token
    # 3. Send invitation email
    # 4. Create pending user record
    
    return {
        "invitation_id": "inv-123",
        "email": request.email,
        "status": "pending",
        "expires_at": (datetime.utcnow() + timedelta(days=7)).isoformat(),
    }


@router.put("/users/{user_id}/role", tags=["Administración"])
async def update_user_role(
    user_id: str,
    request: UpdateUserRoleRequest,
    current_user: dict = Depends(require_admin),
) -> dict:
    """
    Update user role (ADMIN only).
    """
    logger.info(
        "Updating user role",
        user_id=user_id,
        new_role=request.new_role,
    )
    
    # In production, update in database
    
    return {
        "user_id": user_id,
        "new_role": request.new_role,
        "message": "Rol de usuario actualizado",
    }


@router.post("/users/{user_id}/activate", tags=["Administración"])
async def activate_user(
    user_id: str,
    current_user: dict = Depends(require_admin),
) -> dict:
    """
    Activate a user account.
    """
    logger.info(
        "Activating user",
        user_id=user_id,
    )
    
    # In production, update in database
    
    return {
        "user_id": user_id,
        "is_active": True,
        "message": "Usuario activado",
    }


@router.post("/users/{user_id}/deactivate", tags=["Administración"])
async def deactivate_user(
    user_id: str,
    current_user: dict = Depends(require_admin),
) -> dict:
    """
    Deactivate a user account.
    """
    logger.info(
        "Deactivating user",
        user_id=user_id,
    )
    
    # In production, update in database
    
    return {
        "user_id": user_id,
        "is_active": False,
        "message": "Usuario desactivado",
    }


@router.get("/statistics", response_model=SystemStats, tags=["Estadísticas"])
async def get_system_statistics(
    current_user: dict = Depends(require_admin),
) -> SystemStats:
    """
    Get system-wide statistics (ADMIN only).
    """
    # In production, calculate from database
    
    return SystemStats(
        total_companies=100,
        active_users_30d=500,
        analyses_completed_30d=75,
        pending_arco_requests=5,
        compliance_rate_avg=0.72,
        storage_used_gb=2.5,
    )


@router.get("/company/{company_id}/statistics", tags=["Estadísticas"])
async def get_company_statistics(
    company_id: str,
    current_user: dict = Depends(require_dpd),
) -> dict:
    """
    Get company-specific statistics.
    """
    # In production, calculate from database
    
    return {
        "company_id": company_id,
        "total_users": 5,
        "total_analyses": 10,
        "completed_analyses": 8,
        "total_arco_requests": 3,
        "pending_arco_requests": 1,
        "compliance_rate": 0.75,
        "last_analysis_date": "2025-01-15T12:00:00Z",
    }


@router.get("/compliance-overview", tags=["Estadísticas"])
async def get_compliance_overview(
    current_user: dict = Depends(require_dpd),
) -> dict:
    """
    Get compliance overview across all companies.
    """
    # In production, aggregate from database
    
    return {
        "total_companies": 100,
        "by_compliance_level": {
            "excellent": 20,
            "good": 35,
            "fair": 25,
            "poor": 15,
            "critical": 5,
        },
        "average_score": 0.68,
        "common_breaches": [
            {"type": "DPD no registrado", "count": 30},
            {"type": "RAT incompleto", "count": 25},
            {"type": "Sin política de privacidad", "count": 20},
        ],
        "trends": {
            "30d_change": 0.05,
            "direction": "improving",
        },
    }


@router.get("/audit-log", tags=["Administración"])
async def get_audit_log(
    current_user: dict = Depends(require_admin),
    entity_type: Optional[str] = Query(None),
    entity_id: Optional[str] = Query(None),
    user_id: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(100, ge=1, le=500),
) -> dict:
    """
    Get audit log (ADMIN only).
    """
    # In production, fetch from audit log table
    
    return {
        "entries": [
            {
                "id": "audit-123",
                "timestamp": "2025-01-01T12:00:00Z",
                "user_id": "user-123",
                "action": "CREATE",
                "entity_type": "gap_analysis",
                "entity_id": "GA-company-20250101120000",
                "details": {},
            }
        ],
        "total": 1,
        "page": page,
        "per_page": per_page,
    }
