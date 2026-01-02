"""
RAT Generator Module for Treatment Activities Registry.

This module handles the creation and management of the Registro de 
Actividades de Tratamiento (RAT) as required by LOPDP Article 17.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from .rat_generator import (
    RATGenerator,
    RATRegistry,
    RATReport,
    RATValidationResult,
    TreatmentActivity,
    DataCategory,
    LegalBasis,
    DataSubjectType,
    ProcessingPurpose,
    TransferType,
    SecurityMeasure,
    quick_rat_summary,
)

__all__ = [
    "RATGenerator",
    "RATRegistry",
    "RATReport",
    "RATValidationResult",
    "TreatmentActivity",
    "DataCategory",
    "LegalBasis",
    "DataSubjectType",
    "ProcessingPurpose",
    "TransferType",
    "SecurityMeasure",
    "quick_rat_summary",
]
