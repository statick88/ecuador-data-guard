"""
Gap Analysis Module for LOPDP Compliance.

This module provides comprehensive gap analysis capabilities for evaluating
company compliance with Ecuador's Data Protection Law (LOPDP).

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from .obligations import (
    ObligationCategory,
    RiskLevel,
    Obligation,
    OBLIGACIONES_LOPDP,
    get_obligation_by_id,
    get_critical_obligations,
    get_obligations_by_category,
    get_all_obligations,
    get_obligations_summary,
    calculate_average_risk,
)

from .gap_assessor import (
    GapAssessor,
    GapAnalysisResult,
    ObligationEvaluation,
    CategorySummary,
    ComplianceStatus,
    OverallComplianceLevel,
    quick_gap_check,
)

from .risk_matrix import (
    RiskMatrixGenerator,
    RiskMatrixResult,
    RiskItem,
    RiskCell,
    RiskProbability,
    RiskImpact,
    quick_risk_check,
)

from .multas_calculator import (
    MultasCalculator,
    PenaltyCalculationResult,
    PenaltyBreakdown,
    ViolationDetail,
    ViolationSeverity,
    AggravatingFactor,
    MitigatingFactor,
    quick_penalty_estimate,
)

__all__ = [
    # Obligations
    "ObligationCategory",
    "RiskLevel",
    "Obligation",
    "OBLIGACIONES_LOPDP",
    "get_obligation_by_id",
    "get_critical_obligations",
    "get_obligations_by_category",
    "get_all_obligations",
    "get_obligations_summary",
    "calculate_average_risk",
    # Gap Assessor
    "GapAssessor",
    "GapAnalysisResult",
    "ObligationEvaluation",
    "CategorySummary",
    "ComplianceStatus",
    "OverallComplianceLevel",
    "quick_gap_check",
    # Risk Matrix
    "RiskMatrixGenerator",
    "RiskMatrixResult",
    "RiskItem",
    "RiskCell",
    "RiskProbability",
    "RiskImpact",
    "quick_risk_check",
    # Multas Calculator
    "MultasCalculator",
    "PenaltyCalculationResult",
    "PenaltyBreakdown",
    "ViolationDetail",
    "ViolationSeverity",
    "AggravatingFactor",
    "MitigatingFactor",
    "quick_penalty_estimate",
]
