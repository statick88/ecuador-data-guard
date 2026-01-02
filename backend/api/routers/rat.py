"""
RAT Registry API Endpoints.

This module contains endpoints for managing the Registro de 
Actividades de Tratamiento (RAT) as required by LOPDP Article 17.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
import structlog


from ...modules.rat_registry import (
    RATGenerator,
    RATRegistry,
    RATReport,
    TreatmentActivity,
    DataCategory,
    LegalBasis,
    DataSubjectType,
    ProcessingPurpose,
    TransferType,
    SecurityMeasure,
    quick_rat_summary,
)
from ..deps import get_current_user, require_company_admin, check_rate_limit


logger = structlog.get_logger(__name__)

router = APIRouter()


# Request/Response Models
class CompanyInfoRequest(BaseModel):
    """Company information for RAT."""
    company_name: str
    ruc: str = Field(..., description="Registro Único de Contribuyentes")
    legal_representative: str
    dpd_name: Optional[str] = None


class TreatmentActivityRequest(BaseModel):
    """Treatment activity for RAT."""
    name: str = Field(..., min_length=2, max_length=200)
    description: str = Field(..., max_length=1000)
    purposes: List[str] = Field(
        ...,
        description="gestion_comercial, recursos_humanos, marketing, etc."
    )
    data_categories: List[str] = Field(
        ...,
        description="datos_identificacion, datos_contacto, datos_salud, etc."
    )
    data_subjects: List[str] = Field(
        ...,
        description="empleados, clientes, proveedores, etc."
    )
    legal_basis: str = Field(..., description="consentimiento, contrato, obligacion_legal, etc.")
    retention_period: str = Field(..., description="Período de retención")
    transfer_type: str = Field(
        default="no_transfiere",
        description="no_transfiere, nacional, internacional_pais_adecuado, etc."
    )
    third_parties: List[str] = Field(default_factory=list)
    security_measures: List[str] = Field(default_factory=list)
    is_sensitive_data: bool = False
    dpia_required: bool = False
    international_transfers: List[str] = Field(default_factory=list)
    notes: Optional[str] = None


class RATCreateRequest(BaseModel):
    """RAT creation request."""
    company_info: CompanyInfoRequest
    activities: List[TreatmentActivityRequest] = Field(default_factory=list)


class RATCreateResponse(BaseModel):
    """RAT creation response."""
    registry_id: str
    status: str
    company_name: str
    activities_count: int
    valid_until: str
    message: str


class RATResponse(BaseModel):
    """RAT response model."""
    registry_id: str
    company_name: str
    ruc: str
    legal_representative: str
    dpd_name: Optional[str]
    activities_count: int
    total_subjects_affected: int
    total_data_categories: int
    has_international_transfers: bool
    sensitive_data_processing: bool
    created_at: str
    updated_at: str
    valid_until: str
    status: str


class RATValidationResult(BaseModel):
    """RAT validation result."""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    completeness_score: float
    compliance_score: float
    recommendations: List[str]


# Endpoints
@router.post("", response_model=RATCreateResponse, tags=["RAT"])
async def create_rat(
    request: RATCreateRequest,
    current_user: dict = Depends(check_rate_limit),
    company_id: str = Query(..., description="Company ID"),
) -> RATCreateResponse:
    """
    Create a new RAT (Registro de Actividades de Tratamiento).
    """
    logger.info(
        "Creating RAT",
        company_id=company_id,
        company_name=request.company_info.company_name,
        activities_count=len(request.activities),
    )
    
    # Initialize generator
    generator = RATGenerator(company_id=company_id)
    
    # Create activities
    activities = []
    for activity_data in request.activities:
        activity = generator.create_activity(activity_data.model_dump())
        activities.append(activity)
    
    # Create registry
    registry = generator.create_registry(
        company_info=request.company_info.model_dump(),
        activities=activities,
    )
    
    # Validate registry
    validation = generator.validate_registry(registry)
    
    logger.info(
        "RAT created",
        registry_id=registry.registry_id,
        validation_status="valid" if validation.is_valid else "invalid",
    )
    
    return RATCreateResponse(
        registry_id=registry.registry_id,
        status=registry.status,
        company_name=registry.company_name,
        activities_count=len(registry.activities),
        valid_until=registry.valid_until.isoformat(),
        message=f"RAT creado. Completitud: {validation.completeness_score:.0f}%",
    )


@router.get("", tags=["RAT"])
async def list_rat_registries(
    current_user: dict = Depends(get_current_user),
    company_id: str = Query(..., description="Company ID"),
    status_filter: Optional[str] = Query(None, description="Filter by status"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
) -> dict:
    """
    List all RAT registries for the company.
    """
    # In production, fetch from database
    
    return {
        "registries": [
            {
                "registry_id": "RAT-company-20250101",
                "company_name": "Empresa Ejemplo",
                "activities_count": 5,
                "status": "draft",
                "created_at": "2025-01-01T12:00:00Z",
                "valid_until": "2026-01-01T12:00:00Z",
            }
        ],
        "total": 1,
        "page": page,
        "per_page": per_page,
    }


@router.get("/{registry_id}", response_model=RATResponse, tags=["RAT"])
async def get_rat_registry(
    registry_id: str,
    current_user: dict = Depends(get_current_user),
    company_id: str = Query(..., description="Company ID"),
) -> RATResponse:
    """
    Get detailed RAT registry information.
    """
    # In production, fetch from database
    
    return RATResponse(
        registry_id=registry_id,
        company_name="Empresa Ejemplo",
        ruc="1234567890001",
        legal_representative="Juan Pérez",
        dpd_name="María García",
        activities_count=5,
        total_subjects_affected=8,
        total_data_categories=5,
        has_international_transfers=True,
        sensitive_data_processing=True,
        created_at="2025-01-01T12:00:00Z",
        updated_at="2025-01-01T12:00:00Z",
        valid_until="2026-01-01T12:00:00Z",
        status="draft",
    )


@router.put("/{registry_id}", tags=["RAT"])
async def update_rat_registry(
    registry_id: str,
    request: RATCreateRequest,
    current_user: dict = Depends(require_company_admin),
    company_id: str = Query(..., description="Company ID"),
) -> dict:
    """
    Update an existing RAT registry.
    """
    logger.info(
        "Updating RAT",
        registry_id=registry_id,
        company_id=company_id,
    )
    
    # In production, update in database
    
    return {
        "registry_id": registry_id,
        "status": "updated",
        "message": "RAT actualizado exitosamente",
    }


@router.delete("/{registry_id}", tags=["RAT"])
async def delete_rat_registry(
    registry_id: str,
    current_user: dict = Depends(require_company_admin),
    company_id: str = Query(..., description="Company ID"),
) -> dict:
    """
    Delete a RAT registry.
    """
    logger.info(
        "Deleting RAT",
        registry_id=registry_id,
        company_id=company_id,
    )
    
    # In production, delete from database
    
    return {
        "registry_id": registry_id,
        "message": "RAT eliminado exitosamente",
    }


@router.post("/{registry_id}/activities", tags=["RAT"])
async def add_rat_activity(
    registry_id: str,
    activity: TreatmentActivityRequest,
    current_user: dict = Depends(require_company_admin),
    company_id: str = Query(..., description="Company ID"),
) -> dict:
    """
    Add an activity to existing RAT.
    """
    logger.info(
        "Adding RAT activity",
        registry_id=registry_id,
        activity_name=activity.name,
    )
    
    # In production, add to database
    
    return {
        "activity_id": f"ACT-{registry_id}-001",
        "message": "Actividad agregada exitosamente",
    }


@router.get("/{registry_id}/activities/{activity_id}", tags=["RAT"])
async def get_rat_activity(
    registry_id: str,
    activity_id: str,
    current_user: dict = Depends(get_current_user),
    company_id: str = Query(..., description="Company ID"),
) -> dict:
    """
    Get specific activity from RAT.
    """
    # In production, fetch from database
    
    return {
        "activity_id": activity_id,
        "name": "Gestión de Clientes",
        "description": "Tratamiento de datos de clientes para servicios",
        "purposes": ["gestion_comercial", "atencion_clientes"],
        "data_categories": ["datos_identificacion", "datos_contacto"],
        "data_subjects": ["clientes"],
        "legal_basis": "contrato",
        "retention_period": "5 años después de terminación",
        "transfer_type": "no_transfiere",
    }


@router.put("/{registry_id}/activities/{activity_id}", tags=["RAT"])
async def update_rat_activity(
    registry_id: str,
    activity_id: str,
    activity: TreatmentActivityRequest,
    current_user: dict = Depends(require_company_admin),
    company_id: str = Query(..., description="Company ID"),
) -> dict:
    """
    Update an activity in RAT.
    """
    logger.info(
        "Updating RAT activity",
        registry_id=registry_id,
        activity_id=activity_id,
    )
    
    # In production, update in database
    
    return {
        "activity_id": activity_id,
        "message": "Actividad actualizada exitosamente",
    }


@router.delete("/{registry_id}/activities/{activity_id}", tags=["RAT"])
async def delete_rat_activity(
    registry_id: str,
    activity_id: str,
    current_user: dict = Depends(require_company_admin),
    company_id: str = Query(..., description="Company ID"),
) -> dict:
    """
    Delete an activity from RAT.
    """
    logger.info(
        "Deleting RAT activity",
        registry_id=registry_id,
        activity_id=activity_id,
    )
    
    # In production, delete from database
    
    return {
        "activity_id": activity_id,
        "message": "Actividad eliminada exitosamente",
    }


@router.get("/{registry_id}/validate", response_model=RATValidationResult, tags=["RAT"])
async def validate_rat_registry(
    registry_id: str,
    current_user: dict = Depends(get_current_user),
    company_id: str = Query(..., description="Company ID"),
) -> RATValidationResult:
    """
    Validate RAT registry for completeness and compliance.
    """
    # In production, fetch and validate
    
    return RATValidationResult(
        is_valid=True,
        errors=[],
        warnings=["Considerar agregar más detalles a algunas actividades"],
        completeness_score=85.0,
        compliance_score=82.0,
        recommendations=[
            "Completar descripciones de actividades",
            "Especificar medidas de seguridad para todas las actividades",
        ],
    )


@router.get("/{registry_id}/pdf", tags=["RAT"])
async def download_rat_pdf(
    registry_id: str,
    current_user: dict = Depends(get_current_user),
    company_id: str = Query(..., description="Company ID"),
):
    """
    Download RAT as PDF for submission to SPDP.
    """
    from fastapi.responses import FileResponse
    
    # In production, generate and return PDF
    return FileResponse(
        path="/tmp/rat_report.pdf",
        filename=f"RAT_{registry_id}.pdf",
        media_type="application/pdf",
    )


@router.get("/{registry_id}/spdp-format", tags=["RAT"])
async def get_rat_spdp_format(
    registry_id: str,
    current_user: dict = Depends(get_current_user),
    company_id: str = Query(..., description="Company ID"),
) -> dict:
    """
    Get RAT in SPDP submission format.
    """
    # In production, generate in required format
    
    return {
        "registry_id": registry_id,
        "format": "SPDP",
        "content": {
            "empresa": {
                "ruc": "1234567890001",
                "nombre": "Empresa Ejemplo",
            },
            "actividades": [],
        },
    }


# Quick Check Endpoint
@router.post("/quick-check", tags=["Diagnóstico"])
async def quick_rat_check(
    company_data: dict,
    current_user: dict = Depends(get_current_user),
) -> dict:
    """
    Quick check of RAT status.
    """
    result = quick_rat_summary(company_data=company_data)
    return result
