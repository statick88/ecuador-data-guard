"""
Gap Analysis API Endpoints.

This module contains endpoints for LOPDP compliance gap analysis.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
import structlog


from ...modules.gap_analysis import (
    GapAssessor,
    RiskMatrixGenerator,
    MultasCalculator,
    GapAnalysisResult,
    RiskMatrixResult,
    PenaltyCalculationResult,
    quick_gap_check,
    quick_risk_check,
    quick_penalty_estimate,
)
from ..deps import get_current_user, get_company_id, check_rate_limit


logger = structlog.get_logger(__name__)

router = APIRouter()


# Request/Response Models
class CompanyDataRequest(BaseModel):
    """Company data for gap analysis."""
    company_name: str
    company_type: str = Field(..., description="Tipo: PYME, GRAN_EMPRESA, STARTUP, etc.")
    employee_count: int = 0
    data_subjects_count: int = 0
    annual_revenue: float = 1000000.0
    processing_activities: List[str] = Field(default_factory=list)
    policies: List[str] = Field(default_factory=list)
    processes: List[str] = Field(default_factory=list)
    documentation: dict = Field(default_factory=dict)
    general_compliance_score: float = 0.5
    
    # Obligaciones específicas
    dpd_registered: bool = False
    rat_completed: bool = False
    privacy_policy_exists: bool = False
    consent_mechanism_exists: bool = False
    security_measures_exists: bool = False
    data_encryption_enabled: bool = False
    breach_notification_procedure: bool = False
    dpia_completed: bool = False
    cookie_consent_banner: bool = False
    minor_consent_verification: bool = False
    data_portability_process: bool = False
    arco_process_implemented: bool = False
    international_transfer_agreements: bool = False


class GapAnalysisCreateResponse(BaseModel):
    """Response for gap analysis creation."""
    analysis_id: str
    status: str
    message: str


class GapAnalysisResultResponse(BaseModel):
    """Response for gap analysis result."""
    analysis_id: str
    overall_score: float
    overall_level: str
    total_obligations: int
    compliant_count: int
    partial_count: int
    non_compliant_count: int
    estimated_penalty_risk: float
    estimated_penalty_max: float
    compliance_trajectory: str
    critical_findings: List[str]
    priority_actions: List[str]
    recommendations: List[str]
    next_review_date: str
    category_summaries: List[dict]
    obligation_evaluations: List[dict]


class ViolationDetailRequest(BaseModel):
    """Violation detail for penalty calculation."""
    obligation_id: str
    severity: str = Field(..., description="LEVE, MODERADA, GRAVE, MUY_GRAVE, CRITICA")
    days_in_violation: int = 0
    data_subjects_affected: int = 0
    sensitive_data_involved: bool = False
    economic_benefit: float = 0.0
    is_recidivism: bool = False


# Endpoints
@router.post("", response_model=GapAnalysisCreateResponse, tags=["Diagnóstico"])
async def create_gap_analysis(
    company_data: CompanyDataRequest,
    current_user: dict = Depends(check_rate_limit),
    company_id: str = Depends(get_company_id),
) -> GapAnalysisCreateResponse:
    """
    Create a new gap analysis for the company.
    
    Performs a complete compliance assessment based on the provided company data.
    """
    logger.info(
        "Creating gap analysis",
        company_id=company_id,
        company_name=company_data.company_name,
    )
    
    # Initialize assessor
    assessor = GapAssessor(company_id=company_id)
    
    # Perform analysis
    result = await assessor.evaluate_company(
        company_data=company_data.model_dump(),
    )
    
    # In production, save to database
    # await save_gap_analysis(company_id, result)
    
    logger.info(
        "Gap analysis completed",
        company_id=company_id,
        overall_score=result.overall_score,
        overall_level=result.overall_level.value,
    )
    
    return GapAnalysisCreateResponse(
        analysis_id=result.analysis_id,
        status="completed",
        message="Gap analysis completed successfully",
    )


@router.get("", tags=["Diagnóstico"])
async def list_gap_analyses(
    current_user: dict = Depends(get_current_user),
    company_id: str = Depends(get_company_id),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
) -> dict:
    """
    List all gap analyses for the company.
    """
    # In production, fetch from database with pagination
    
    return {
        "analyses": [
            {
                "analysis_id": "GA-company-20250101120000",
                "overall_score": 0.72,
                "overall_level": "good",
                "created_at": "2025-01-01T12:00:00Z",
            }
        ],
        "total": 1,
        "page": page,
        "per_page": per_page,
    }


@router.get("/{analysis_id}", response_model=GapAnalysisResultResponse, tags=["Diagnóstico"])
async def get_gap_analysis(
    analysis_id: str,
    current_user: dict = Depends(get_current_user),
    company_id: str = Depends(get_company_id),
) -> GapAnalysisResultResponse:
    """
    Get detailed gap analysis results.
    """
    # In production, fetch from database
    # result = await get_gap_analysis_by_id(analysis_id)
    
    # Placeholder return
    return GapAnalysisResultResponse(
        analysis_id=analysis_id,
        overall_score=0.72,
        overall_level="good",
        total_obligations=15,
        compliant_count=8,
        partial_count=4,
        non_compliant_count=3,
        estimated_penalty_risk=15000.0,
        estimated_penalty_max=50000.0,
        compliance_trajectory="MEJORANDO",
        critical_findings=[
            "CRÍTICO: Registro del DPD no está implementado",
            "URGENTE: RAT incompleto",
        ],
        priority_actions=[
            "[1] Registrar DPD antes del 31/12/2025",
            "[3] Completar Registro de Actividades de Tratamiento",
        ],
        recommendations=[
            "Priorizar el cumplimiento de obligaciones críticas",
            "Designar un DPD interno o externo",
        ],
        next_review_date="2025-04-01",
        category_summaries=[],
        obligation_evaluations=[],
    )


@router.delete("/{analysis_id}", tags=["Diagnóstico"])
async def delete_gap_analysis(
    analysis_id: str,
    current_user: dict = Depends(require_company_admin),
    company_id: str = Depends(get_company_id),
) -> dict:
    """
    Delete a gap analysis.
    """
    logger.info(
        "Deleting gap analysis",
        analysis_id=analysis_id,
        company_id=company_id,
    )
    
    # In production, delete from database
    
    return {
        "message": "Gap analysis deleted successfully",
        "analysis_id": analysis_id,
    }


@router.get("/{analysis_id}/report/pdf", tags=["Diagnóstico"])
async def download_gap_analysis_pdf(
    analysis_id: str,
    current_user: dict = Depends(get_current_user),
    company_id: str = Depends(get_company_id),
) -> FileResponse:
    """
    Download gap analysis report as PDF.
    """
    # In production, generate PDF and return file
    from fastapi.responses import FileResponse
    
    # Placeholder
    return FileResponse(
        path="/tmp/sample_report.pdf",
        filename=f"gap_analysis_{analysis_id}.pdf",
        media_type="application/pdf",
    )


@router.get("/{analysis_id}/report/markdown", tags=["Diagnóstico"])
async def download_gap_analysis_markdown(
    analysis_id: str,
    current_user: dict = Depends(get_current_user),
    company_id: str = Depends(get_company_id),
) -> dict:
    """
    Download gap analysis report as Markdown.
    """
    # In production, generate Markdown and return
    
    return {
        "analysis_id": analysis_id,
        "report": "# Gap Analysis Report\n\n...",
        "format": "markdown",
    }


# Risk Matrix Endpoints
@router.get("/{analysis_id}/risk-matrix", tags=["Riesgos"])
async def get_risk_matrix(
    analysis_id: str,
    current_user: dict = Depends(get_current_user),
    company_id: str = Depends(get_company_id),
) -> dict:
    """
    Get risk matrix for a gap analysis.
    """
    # In production, generate from GapAnalysisResult
    generator = RiskMatrixGenerator(company_id=company_id)
    result = generator.generate_matrix()
    
    return {
        "analysis_id": analysis_id,
        "total_risks": result.total_risks,
        "high_risks": result.high_risks,
        "medium_risks": result.medium_risks,
        "low_risks": result.low_risks,
        "traffic_light": result.traffic_light_summary,
        "average_inherent_risk": result.average_inherent_risk,
        "average_residual_risk": result.average_residual_risk,
        "risk_reduction": result.risk_reduction_percentage,
        "critical_findings": result.critical_findings,
        "recommendations": result.recommendations,
    }


# Penalty Calculator Endpoints
@router.post("/penalties/calculate", tags=["Multas"])
async def calculate_penalties(
    violations: List[ViolationDetailRequest],
    annual_revenue: float = Query(1000000.0, description="Annual revenue in USD"),
    current_user: dict = Depends(check_rate_limit),
    company_id: str = Depends(get_company_id),
) -> dict:
    """
    Calculate potential penalties for violations.
    """
    logger.info(
        "Calculating penalties",
        company_id=company_id,
        violations_count=len(violations),
    )
    
    calculator = MultasCalculator(
        company_id=company_id,
        annual_revenue=annual_revenue,
    )
    
    result = calculator.calculate_penalties(
        violations=[v.model_dump() for v in violations],
    )
    
    return {
        "annual_revenue": result.annual_revenue,
        "max_penalty_1_percent": result.max_penalty_1_percent,
        "total_base_penalties": result.total_base_penalties,
        "total_with_adjustments": result.total_with_adjustments,
        "capped_penalty": result.capped_penalty,
        "payment_deadline": result.payment_deadline.isoformat(),
        "appeals_deadline": result.appeals_deadline.isoformat(),
        "recommendations": result.recommendations,
    }


@router.get("/penalties/estimate", tags=["Multas"])
async def estimate_penalty_risk(
    annual_revenue: float = Query(1000000.0),
    non_compliant_obligations: List[str] = Query(default_factory=list),
    current_user: dict = Depends(get_current_user),
    company_id: str = Depends(get_company_id),
) -> dict:
    """
    Estimate penalty risk based on non-compliant obligations.
    """
    calculator = MultasCalculator(
        company_id=company_id,
        annual_revenue=annual_revenue,
    )
    
    result = calculator.estimate_penalty_risk(
        gap_analysis_result={
            "non_compliant": non_compliant_obligations,
        },
    )
    
    return result


# Quick Check Endpoints
@router.post("/quick-check", tags=["Diagnóstico"])
async def quick_gap_check(
    company_data: CompanyDataRequest,
    current_user: dict = Depends(get_current_user),
) -> dict:
    """
    Perform a quick gap check for rapid assessment.
    
    Only evaluates critical obligations.
    """
    result = await quick_gap_check(
        company_data=company_data.model_dump(),
        company_id="quick-check",
    )
    
    return result


@router.post("/quick-risk-check", tags=["Riesgos"])
async def quick_risk_check_endpoint(
    company_data: dict,
    current_user: dict = Depends(get_current_user),
) -> dict:
    """
    Perform a quick risk check.
    """
    result = quick_risk_check(company_data=company_data)
    return result
