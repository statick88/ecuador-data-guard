"""
RAT Generator Module for Treatment Activities Registry.

This module handles the creation and management of the Registro de 
Actividades de Tratamiento (RAT) as required by LOPDP Article 17.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List
import structlog


logger = structlog.get_logger(__name__)


class DataCategory(Enum):
    """Categories of personal data."""
    DATOS_IDENTIFICACION = "datos_identificacion"
    DATOS_CONTACTO = "datos_contacto"
    DATOS_LABORALES = "datos_laborales"
    DATOS_FINANCIEROS = "datos_financieros"
    DATOS_SALUD = "datos_salud"
    DATOS_BIOMETRICOS = "datos_biometricos"
    DATOS_UBICACION = "datos_ubicacion"
    DATOS_COMPORTAMIENTO = "datos_comportamiento"
    DATOS_OPINION = "datos_opinion"
    DATOS_ORIGEN = "datos_origen"


class LegalBasis(Enum):
    """Legal bases for data processing under LOPDP."""
    CONSENTIMIENTO = "consentimiento"
    CONTRATO = "contrato"
    OBLIGACION_LEGAL = "obligacion_legal"
    VITAL_INTERESTS = "vital_interests"
    MISION_DIFUNDIR = "mision_difundir"
    RECLAMO_DERECHOS = "reclamo_derechos"
    INTERES_LEGITIMO = "interes_legitimo"
    OTRO = "otro"


class DataSubjectType(Enum):
    """Types of data subjects."""
    EMPLEADOS = "empleados"
    CLIENTES = "clientes"
    PROVEEDORES = "proveedores"
    USUARIOS_WEB = "usuarios_web"
    MENORES_EDAD = "menores_edad"
    PACIENTES = "pacientes"
    ESTUDIANTES = "estudiantes"
    ASOCIADOS = "asociados"
    OTROS = "otros"


class ProcessingPurpose(Enum):
    """Purposes for data processing."""
    GESTION_COMERCIAL = "gestion_comercial"
    RECURSOS_HUMANOS = "recursos_humanos"
    MARKETING = "marketing"
    SERVICIOS_FINANCIEROS = "servicios_financieros"
    SALUD = "salud"
    EDUCACION = "educacion"
    SEGURIDAD = "seguridad"
    CUMPLIMIENTO_LEGAL = "cumplimiento_legal"
    ATENCION_CLIENTES = "atencion_clientes"
    INVESTIGACION = "investigacion"
    OTRO = "otro"


class TransferType(Enum):
    """Types of data transfers."""
    NO_TRANSFIERE = "no_transfiere"
    NACIONAL = "nacional"
    INTERNACIONAL_PAIS_ADECUADO = "internacional_pais_adecuado"
    INTERNACIONAL_GARANTIAS = "internacional_garantias"
    INTERNACIONAL_SIN_GARANTIAS = "internacional_sin_garantias"


class SecurityMeasure(Enum):
    """Security measures for data protection."""
    ENCRIPTACION = "encriptacion"
    CONTROL_ACCESO = "control_acceso"
    BACKUP = "backup"
    AUDITORIA = "auditoria"
    SEGURIDAD_FISICA = "seguridad_fisica"
    ANONIMIZACION = "anonimizization"
    PSEUDONIMIZACION = "pseudonimizacion"
    FIREWALL = "firewall"
    ANTIVIRUS = "antivirus"
    VPN = "vpn"
    OTRO = "otro"


@dataclass
class TreatmentActivity:
    """Individual treatment activity in the RAT."""
    activity_id: str
    name: str
    description: str
    purposes: List[ProcessingPurpose]
    data_categories: List[DataCategory]
    data_subjects: List[DataSubjectType]
    legal_basis: LegalBasis
    retention_period: str  # e.g., "5 años", "permanente"
    transfer_type: TransferType
    third_parties: List[str]
    security_measures: List[SecurityMeasure]
    is_sensitive_data: bool
    dpia_required: bool
    international_transfers: List[str]
    notes: Optional[str] = None


@dataclass
class RATRegistry:
    """Complete RAT Registry for a company."""
    registry_id: str
    company_id: str
    company_name: str
    ruc: str
    legal_representative: str
    dpd_name: Optional[str]  # Delegado de Protección de Datos
    activities: List[TreatmentActivity]
    total_subjects_affected: int
    total_data_categories: int
    has_international_transfers: bool
    sensitive_data_processing: bool
    created_at: datetime
    updated_at: datetime
    valid_until: datetime
    version: str = "1.0.0"
    status: str = "draft"  # draft, published, archived


@dataclass
class RATValidationResult:
    """Result of RAT validation."""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    completeness_score: float
    compliance_score: float
    recommendations: List[str]


@dataclass
class RATReport:
    """RAT Report for submission to SPDP."""
    registry: RATRegistry
    generated_at: datetime
    summary: dict
    activities_summary: dict
    export_format: str  # pdf, xlsx, json
    file_path: Optional[str]
    file_size: Optional[int]


class RATGenerator:
    """
    Generator for Registro de Actividades de Tratamiento (RAT).
    
    This class manages the creation, validation, and export of the
    RAT as required by LOPDP Article 17.
    
    Attributes:
        company_id: The unique identifier of the company.
    """
    
    def __init__(self, company_id: str):
        """
        Initialize the RAT Generator.
        
        Args:
            company_id: The unique identifier of the company.
        """
        self.company_id = company_id
        self._activities: dict[str, TreatmentActivity] = {}
        
        logger.info(
            "RATGenerator initialized",
            company_id=company_id,
        )
    
    def create_activity(
        self,
        activity_data: dict,
    ) -> TreatmentActivity:
        """
        Create a new treatment activity.
        
        Args:
            activity_data: Dictionary with activity information.
            
        Returns:
            TreatmentActivity object.
        """
        activity_id = f"ACT-{self.company_id}-{len(self._activities) + 1:03d}"
        
        # Parse enums
        purposes = [
            ProcessingPurpose(p) for p in activity_data.get("purposes", [])
            if p in [e.value for e in ProcessingPurpose]
        ]
        
        data_categories = [
            DataCategory(c) for c in activity_data.get("data_categories", [])
            if c in [e.value for e in DataCategory]
        ]
        
        data_subjects = [
            DataSubjectType(s) for s in activity_data.get("data_subjects", [])
            if s in [e.value for e in DataSubjectType]
        ]
        
        security_measures = [
            SecurityMeasure(m) for m in activity_data.get("security_measures", [])
            if m in [e.value for e in SecurityMeasure]
        ]
        
        activity = TreatmentActivity(
            activity_id=activity_id,
            name=activity_data.get("name", ""),
            description=activity_data.get("description", ""),
            purposes=purposes,
            data_categories=data_categories,
            data_subjects=data_subjects,
            legal_basis=LegalBasis(activity_data.get("legal_basis", "consentimiento")),
            retention_period=activity_data.get("retention_period", ""),
            transfer_type=TransferType(activity_data.get("transfer_type", "no_transfiere")),
            third_parties=activity_data.get("third_parties", []),
            security_measures=security_measures,
            is_sensitive_data=activity_data.get("is_sensitive_data", False),
            dpia_required=activity_data.get("dpia_required", False),
            international_transfers=activity_data.get("international_transfers", []),
            notes=activity_data.get("notes"),
        )
        
        self._activities[activity_id] = activity
        
        logger.info(
            "Treatment activity created",
            activity_id=activity_id,
            name=activity.name,
        )
        
        return activity
    
    def create_registry(
        self,
        company_info: dict,
        activities: Optional[List[TreatmentActivity]] = None,
    ) -> RATRegistry:
        """
        Create complete RAT Registry.
        
        Args:
            company_info: Dictionary with company information.
            activities: Optional list of activities (uses stored if None).
            
        Returns:
            RATRegistry object.
        """
        if activities is None:
            activities = list(self._activities.values())
        
        # Calculate summaries
        total_subjects = self._calculate_total_subjects(activities)
        total_categories = self._count_data_categories(activities)
        has_transfers = any(
            a.transfer_type != TransferType.NO_TRANSFIERE for a in activities
        )
        has_sensitive = any(a.is_sensitive_data for a in activities)
        
        registry_id = f"RAT-{self.company_id}-{datetime.utcnow().strftime('%Y%m%d')}"
        
        # Valid for 1 year
        valid_until = datetime.utcnow() + timedelta(days=365)
        
        registry = RATRegistry(
            registry_id=registry_id,
            company_id=self.company_id,
            company_name=company_info.get("company_name", ""),
            ruc=company_info.get("ruc", ""),
            legal_representative=company_info.get("legal_representative", ""),
            dpd_name=company_info.get("dpd_name"),
            activities=activities,
            total_subjects_affected=total_subjects,
            total_data_categories=total_categories,
            has_international_transfers=has_transfers,
            sensitive_data_processing=has_sensitive,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            valid_until=valid_until,
        )
        
        logger.info(
            "RAT Registry created",
            registry_id=registry_id,
            activities_count=len(activities),
        )
        
        return registry
    
    def validate_registry(
        self,
        registry: RATRegistry,
    ) -> RATValidationResult:
        """
        Validate RAT Registry for completeness and compliance.
        
        Args:
            registry: The RAT Registry to validate.
            
        Returns:
            RATValidationResult with validation results.
        """
        errors: List[str] = []
        warnings: List[str] = []
        recommendations: List[str] = []
        
        # Check required fields
        if not registry.company_name:
            errors.append("Nombre de la empresa es requerido")
        if not registry.ruc:
            errors.append("RUC de la empresa es requerido")
        if not registry.legal_representative:
            errors.append("Representante legal es requerido")
        
        # Check activities
        if len(registry.activities) == 0:
            errors.append("El RAT debe incluir al menos una actividad de tratamiento")
            warnings.append("No se han registrado actividades de tratamiento")
        
        # Check each activity
        for activity in registry.activities:
            if not activity.name:
                errors.append(f"Actividad {activity.activity_id}: nombre es requerido")
            if not activity.description:
                warnings.append(f"Actividad {activity.activity_id}: descripción faltante")
            if not activity.purposes:
                errors.append(f"Actividad {activity.activity_id}: al menos un propósito es requerido")
            if not activity.data_categories:
                errors.append(f"Actividad {activity.activity_id}: al menos una categoría de datos es requerida")
            if not activity.data_subjects:
                warnings.append(f"Actividad {activity.activity_id}: tipos de titulares no especificados")
            if not activity.legal_basis:
                errors.append(f"Actividad {activity.activity_id}: base legal es requerida")
            if not activity.retention_period:
                warnings.append(f"Actividad {activity.activity_id}: período de retención no especificado")
            
            # Sensitive data checks
            if activity.is_sensitive_data and not activity.dpia_required:
                warnings.append(
                    f"Actividad {activity.activity_id}: datos sensibles requieren EIPD (Evaluación de Impacto)"
                )
            
            # Transfer checks
            if activity.transfer_type not in [TransferType.NO_TRANSFIERE, TransferType.NACIONAL]:
                if not activity.international_transfers:
                    errors.append(
                        f"Actividad {activity.activity_id}: transferencias internacionales requieren especificar países"
                    )
        
        # Security measures check
        activities_without_security = [
            a for a in registry.activities
            if not a.security_measures or len(a.security_measures) < 2
        ]
        if activities_without_security:
            warnings.append(
                f"{len(activities_without_security)} actividad(es) tienen medidas de seguridad insuficientes"
            )
        
        # Calculate scores
        max_score = 100
        error_penalty = min(50, len(errors) * 10)
        warning_penalty = min(30, len(warnings) * 5)
        completeness_score = max(0, 100 - error_penalty - warning_penalty)
        
        # Compliance score based on LOPDP requirements
        compliance_score = completeness_score
        if registry.has_international_transfers:
            compliance_score -= 5
        if registry.sensitive_data_processing:
            compliance_score -= 5
        
        compliance_score = max(0, compliance_score)
        
        # Generate recommendations
        if errors:
            recommendations.append("Corregir errores antes de enviar a la SPDP")
        if warnings:
            recommendations.append("Revisar advertencias para mejorar cumplimiento")
        if registry.sensitive_data_processing:
            recommendations.append("Realizar Evaluaciones de Impacto a la Privacidad (EIPD) para datos sensibles")
        if registry.has_international_transfers:
            recommendations.append(
                "Verificar que las transferencias internacionales cumplan con Art. 26-29 LOPDP"
            )
        recommendations.append("Actualizar RAT anualmente o ante cambios significativos")
        
        return RATValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            completeness_score=completeness_score,
            compliance_score=compliance_score,
            recommendations=recommendations,
        )
    
    def generate_report(
        self,
        registry: RATRegistry,
        format: str = "json",
    ) -> RATReport:
        """
        Generate RAT Report for submission or export.
        
        Args:
            registry: The RAT Registry.
            format: Export format (json, pdf, xlsx).
            
        Returns:
            RATReport object.
        """
        # Generate summary
        summary = {
            "company_name": registry.company_name,
            "ruc": registry.ruc,
            "total_activities": len(registry.activities),
            "total_subjects": registry.total_subjects_affected,
            "total_categories": registry.total_data_categories,
            "has_transfers": registry.has_international_transfers,
            "has_sensitive": registry.sensitive_data_processing,
            "valid_until": registry.valid_until.isoformat(),
        }
        
        # Generate activities summary
        activities_summary = {}
        for activity in registry.activities:
            activities_summary[activity.activity_id] = {
                "name": activity.name,
                "purposes": [p.value for p in activity.purposes],
                "data_categories": [c.value for c in activity.data_categories],
                "data_subjects": [s.value for s in activity.data_subjects],
                "legal_basis": activity.legal_basis.value,
                "transfer_type": activity.transfer_type.value,
                "is_sensitive": activity.is_sensitive_data,
            }
        
        file_path = None
        file_size = None
        
        # Generate file based on format
        if format == "json":
            import json
            content = json.dumps({
                "registry": registry.__dict__,
                "summary": summary,
                "activities": activities_summary,
            }, indent=2, default=str)
            file_path = f"/tmp/rat_{registry.registry_id}.json"
            file_size = len(content.encode('utf-8'))
        
        elif format == "pdf":
            # PDF generation would use reportlab or similar
            file_path = f"/tmp/rat_{registry.registry_id}.pdf"
        
        elif format == "xlsx":
            # Excel generation would use openpyxl or similar
            file_path = f"/tmp/rat_{registry.registry_id}.xlsx"
        
        return RATReport(
            registry=registry,
            generated_at=datetime.utcnow(),
            summary=summary,
            activities_summary=activities_summary,
            export_format=format,
            file_path=file_path,
            file_size=file_size,
        )
    
    def _calculate_total_subjects(self, activities: List[TreatmentActivity]) -> int:
        """Calculate total data subjects affected."""
        subjects_counted = set()
        for activity in activities:
            for subject in activity.data_subjects:
                subjects_counted.add(subject.value)
        return len(subjects_counted)
    
    def _count_data_categories(self, activities: List[TreatmentActivity]) -> int:
        """Count total unique data categories."""
        categories_counted = set()
        for activity in activities:
            for category in activity.data_categories:
                categories_counted.add(category.value)
        return len(categories_counted)
    
    def get_activity(self, activity_id: str) -> Optional[TreatmentActivity]:
        """Get activity by ID."""
        return self._activities.get(activity_id)
    
    def list_activities(self) -> List[TreatmentActivity]:
        """List all activities."""
        return list(self._activities.values())
    
    def update_activity(
        self,
        activity_id: str,
        updates: dict,
    ) -> Optional[TreatmentActivity]:
        """Update an existing activity."""
        activity = self._activities.get(activity_id)
        if not activity:
            return None
        
        # Apply updates
        for key, value in updates.items():
            if hasattr(activity, key):
                setattr(activity, key, value)
        
        return activity
    
    def delete_activity(self, activity_id: str) -> bool:
        """Delete an activity."""
        if activity_id in self._activities:
            del self._activities[activity_id]
            return True
        return False


# Import timedelta at module level
from datetime import timedelta


def quick_rat_summary(
    company_data: dict,
    company_id: str = "quick-check",
) -> dict:
    """
    Generate quick RAT summary for a company.
    
    Args:
        company_data: Basic company information.
        company_id: Company identifier.
        
    Returns:
        Dictionary with quick RAT status.
    """
    generator = RATGenerator(company_id=company_id)
    
    # Add activities from company data
    activities = company_data.get("treatment_activities", [])
    for activity_data in activities:
        generator.create_activity(activity_data)
    
    # Create registry
    company_info = {
        "company_name": company_data.get("company_name", ""),
        "ruc": company_data.get("ruc", ""),
        "legal_representative": company_data.get("legal_representative", ""),
        "dpd_name": company_data.get("dpd_name"),
    }
    
    registry = generator.create_registry(company_info)
    validation = generator.validate_registry(registry)
    
    return {
        "company_id": company_id,
        "activities_count": len(registry.activities),
        "subjects_types": [s.value for s in registry.activities[0].data_subjects] if registry.activities else [],
        "categories_count": registry.total_data_categories,
        "has_international_transfers": registry.has_international_transfers,
        "has_sensitive_data": registry.sensitive_data_processing,
        "validation_status": "VALID" if validation.is_valid else "INVALID",
        "completeness_score": validation.completeness_score,
        "compliance_score": validation.compliance_score,
    }
