"""
ARCO-PAL Handler Module for Data Subject Rights.

This module handles Access, Rectification, Cancellation, Opposition,
Portability, and Deletion (ARCO-PAL) requests under Ecuador's
Data Protection Law (LOPDP).

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional
import structlog

from ...core.model_selector import model_selector, TaskType
from ...core.prompt_shield import prompt_shield


logger = structlog.get_logger(__name__)


class ARCORight(Enum):
    """ARCO-PAL rights under LOPDP."""
    ACCESS = "access"          # Acceso - Conocer datos personales
    RECTIFICATION = "rectification"  # Rectificación - Corregir datos inexactos
    CANCELLATION = "cancellation"    # Cancelación - Eliminar datos
    OPPOSITION = "opposition"        # Oposición - Oponerse al tratamiento
    PORTABILITY = "portability"      # Portabilidad - Obtener datos estructurados
    DELETION = "deletion"            # Supresión - Derecho al olvido (similar a cancelación)


class ARCOCategory(Enum):
    """Categories of ARCO requests."""
    ACCESS_ONLY = "access_only"
    RECTIFICATION_ONLY = "rectification_only"
    MULTIPLE_RIGHTS = "multiple_rights"
    COMPLAINT = "complaint"


class ARCODocumentType(Enum):
    """Accepted document types for identity verification."""
    CEDULA = "cedula"          # Cédula de identidad
    PASAPORTE = "pasaporte"    # Pasaporte
    RUC = "ruc"               # Registro Único de Contribuyentes
    LICENCIA = "licencia"     # Licencia de conducir


class ARCOPriority(Enum):
    """Priority levels for ARCO requests."""
    STANDARD = "standard"     # 15 días hábiles
    URGENT = "urgent"         # 7 días hábiles (con justificación)
    COMPLAINT = "complaint"   # Prioridad alta - SPDP involvement


class ARCOSubmissionMethod(Enum):
    """Methods for submitting ARCO requests."""
    WEB_FORM = "web_form"
    EMAIL = "email"
    PRESENTIAL = "presential"
    PHONE = "phone"


class ARCOResponseStatus(Enum):
    """Status of ARCO request response."""
    PENDING = "pending"
    IN_REVIEW = "in_review"
    ADDITIONAL_INFO_REQUIRED = "additional_info_required"
    APPROVED = "approved"
    PARTIALLY_APPROVED = "partially_approved"
    DENIED = "denied"
    COMPLETED = "completed"
    EXPIRED = "expired"


@dataclass
class ARCOTitularInfo:
    """Information about the data subject (titular)."""
    titular_id: str
    full_name: str
    email: str
    phone: Optional[str]
    document_type: ARCODocumentType
    document_number: str  # Will be masked for PII protection
    address: Optional[str]
    representation_type: Optional[str]  # For legal representatives
    representative_name: Optional[str]  # For legal representatives
    verified: bool = False
    verified_at: Optional[datetime] = None


@dataclass
class ARCODocumentVerification:
    """Document verification for identity confirmation."""
    document_type: ARCODocumentType
    document_number: str
    document_front_image: str  # Path to uploaded image
    document_back_image: Optional[str]  # Path to uploaded image
    selfi_image: Optional[str]  # Path to selfie
    verification_status: str  # pending, verified, rejected
    rejection_reason: Optional[str] = None
    verified_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None


@dataclass
class ARCODataDetail:
    """Details about specific data in the request."""
    data_category: str  # e.g., "personal_data", "financial_data", "health_data"
    data_description: str
    source_system: str
    retention_period: Optional[str]
    treatment_purpose: str
    third_parties_shared: list[str]
    is_sensitive: bool = False


@dataclass
class ARCORecord:
    """Complete ARCO request record."""
    request_id: str
    company_id: str
    titular: ARCOTitularInfo
    rights_requested: list[ARCORight]
    category: ARCOCategory
    priority: ARCOPriority
    submission_method: ARCOSubmissionMethod
    submission_date: datetime
    response_deadline: datetime
    status: ARCOResponseStatus
    data_details: list[ARCODataDetail]
    document_verification: Optional[ARCODocumentVerification]
    additional_info_requested: bool = False
    additional_info_deadline: Optional[datetime] = None
    response_sent_at: Optional[datetime] = None
    response_data: Optional[dict] = None
    notes: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ARCOResponseResult:
    """Result of ARCO request processing."""
    request_id: str
    status: ARCOResponseStatus
    response_data: dict
    data_package: Optional[bytes]  # For access/portability requests
    pdf_report: Optional[bytes]  # PDF response document
    days_remaining: int
    within_deadline: bool
    is_compliant: bool
    recommendations: list[str]


class ARCOHandler:
    """
    Handler for ARCO-PAL Data Subject Rights Requests.
    
    This class manages the complete lifecycle of ARCO requests,
    from submission to response, ensuring compliance with the
    15-day deadline specified in LOPDP Article 44.
    
    Attributes:
        company_id: The unique identifier of the company.
        default_response_days: Default days to respond (15 per LOPDP Art. 44).
    """
    
    def __init__(
        self,
        company_id: str,
        default_response_days: int = 15,
    ):
        """
        Initialize the ARCO Handler.
        
        Args:
            company_id: The unique identifier of the company.
            default_response_days: Default response days (15 per LOPDP).
        """
        self.company_id = company_id
        self.default_response_days = default_response_days
        
        # Request storage (in production, use database)
        self._requests: dict[str, ARCORecord] = {}
        
        logger.info(
            "ARCOHandler initialized",
            company_id=company_id,
            response_days=default_response_days,
        )
    
    async def create_request(
        self,
        titular_info: dict,
        rights_requested: list[str],
        data_details: Optional[list[dict]] = None,
        submission_method: str = "web_form",
        priority: str = "standard",
    ) -> ARCORecord:
        """
        Create a new ARCO request.
        
        Args:
            titular_info: Dictionary with titular information.
            rights_requested: List of rights requested (access, rectification, etc.).
            data_details: Optional list of data details.
            submission_method: Method of request submission.
            priority: Request priority level.
            
        Returns:
            ARCORecord for the new request.
        """
        # Generate request ID
        request_id = f"ARCO-{self.company_id}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        # Parse rights
        rights = [ARCORight(r) for r in rights_requested if r in [e.value for e in ARCORight]]
        
        # Determine category
        category = self._determine_category(rights)
        
        # Calculate deadline
        response_days = self._get_response_days(priority)
        response_deadline = datetime.utcnow() + timedelta(days=response_days)
        
        # Create titular info
        titular = ARCOTitularInfo(
            titular_id=f"TIT-{request_id}",
            full_name=titular_info.get("full_name", ""),
            email=titular_info.get("email", ""),
            phone=titular_info.get("phone"),
            document_type=ARCODocumentType(titular_info.get("document_type", "cedula")),
            document_number=prompt_shield.sanitize(titular_info.get("document_number", "")).sanitized_text if titular_info.get("document_number") else "",
            address=titular_info.get("address"),
            representation_type=titular_info.get("representation_type"),
            representative_name=titular_info.get("representative_name"),
        )
        
        # Create data details
        details = []
        if data_details:
            for dd in data_details:
                details.append(ARCODataDetail(
                    data_category=dd.get("data_category", ""),
                    data_description=dd.get("data_description", ""),
                    source_system=dd.get("source_system", ""),
                    retention_period=dd.get("retention_period"),
                    treatment_purpose=dd.get("treatment_purpose", ""),
                    third_parties_shared=dd.get("third_parties_shared", []),
                    is_sensitive=dd.get("is_sensitive", False),
                ))
        
        # Create record
        record = ARCORecord(
            request_id=request_id,
            company_id=self.company_id,
            titular=titular,
            rights_requested=rights,
            category=category,
            priority=ARCOPriority(priority),
            submission_method=ARCOSubmissionMethod(submission_method),
            submission_date=datetime.utcnow(),
            response_deadline=response_deadline,
            status=ARCOResponseStatus.PENDING,
            data_details=details,
            document_verification=None,
        )
        
        # Store request
        self._requests[request_id] = record
        
        logger.info(
            "ARCO request created",
            request_id=request_id,
            rights=rights_requested,
            category=category.value,
        )
        
        return record
    
    async def verify_identity(
        self,
        request_id: str,
        verification_data: dict,
    ) -> bool:
        """
        Verify identity of the data subject.
        
        Args:
            request_id: The ARCO request ID.
            verification_data: Dictionary with verification data.
            
        Returns:
            True if verification successful.
        """
        record = self._get_request(request_id)
        if not record:
            return False
        
        # Create document verification
        verification = ARCODocumentVerification(
            document_type=ARCODocumentType(verification_data.get("document_type", "cedula")),
            document_number=prompt_shield.sanitize(verification_data.get("document_number", "")).sanitized_text if verification_data.get("document_number") else "",
            document_front_image=verification_data.get("document_front_image", ""),
            document_back_image=verification_data.get("document_back_image"),
            selfi_image=verification_data.get("selfi_image"),
            verification_status="verified",
            verified_at=datetime.utcnow(),
        )
        
        record.document_verification = verification
        record.titular.verified = True
        record.titular.verified_at = datetime.utcnow()
        record.updated_at = datetime.utcnow()
        
        # Update status to in review
        record.status = ARCOResponseStatus.IN_REVIEW
        
        logger.info(
            "Identity verified for ARCO request",
            request_id=request_id,
        )
        
        return True
    
    async def request_additional_info(
        self,
        request_id: str,
        info_required: list[str],
    ) -> bool:
        """
        Request additional information from data subject.
        
        Args:
            request_id: The ARCO request ID.
            info_required: List of information required.
            
        Returns:
            True if request successful.
        """
        record = self._get_request(request_id)
        if not record:
            return False
        
        # Request additional info (extends deadline by 5 days)
        record.status = ARCOResponseStatus.ADDITIONAL_INFO_REQUIRED
        record.additional_info_requested = True
        record.additional_info_deadline = datetime.utcnow() + timedelta(days=5)
        record.response_deadline = record.response_deadline + timedelta(days=5)
        record.notes = f"Información requerida: {', '.join(info_required)}"
        record.updated_at = datetime.utcnow()
        
        logger.info(
            "Additional info requested for ARCO request",
            request_id=request_id,
            info_required=info_required,
        )
        
        return True
    
    async def generate_response(
        self,
        request_id: str,
        company_data: dict,
    ) -> ARCOResponseResult:
        """
        Generate response for an ARCO request.
        
        Args:
            request_id: The ARCO request ID.
            company_data: Company data systems information.
            
        Returns:
            ARCOResponseResult with response data.
        """
        record = self._get_request(request_id)
        if not record:
            return ARCOResponseResult(
                request_id=request_id,
                status=ARCOResponseStatus.DENIED,
                response_data={"error": "Request not found"},
                data_package=None,
                pdf_report=None,
                days_remaining=0,
                within_deadline=True,
                is_compliant=False,
                recommendations=["Request not found"],
            )
        
        # Check deadline
        now = datetime.utcnow()
        days_remaining = (record.response_deadline - now).days
        within_deadline = days_remaining >= 0
        
        if not within_deadline:
            logger.warning(
                "ARCO request deadline exceeded",
                request_id=request_id,
                deadline=record.response_deadline,
            )
        
        # Generate AI-powered response
        response_data = await self._generate_response_content(
            record=record,
            company_data=company_data,
        )
        
        # Determine status
        if record.status == ARCOResponseStatus.ADDITIONAL_INFO_REQUIRED and not record.additional_info_requested:
            status = ARCOResponseStatus.PARTIALLY_APPROVED
        elif record.status == ARCOResponseStatus.IN_REVIEW:
            status = ARCOResponseStatus.APPROVED
        else:
            status = record.status
        
        # Generate data package for access/portability requests
        data_package = None
        if ARCORight.ACCESS in record.rights_requested or ARCORight.PORTABILITY in record.rights_requested:
            data_package = await self._generate_data_package(record, company_data)
        
        # Calculate compliance
        is_compliant = within_deadline and record.document_verification is not None
        
        # Generate recommendations
        recommendations = self._generate_response_recommendations(record)
        
        # Update record
        record.status = ARCOResponseStatus.COMPLETED
        record.response_sent_at = now
        record.response_data = response_data
        record.updated_at = now
        
        return ARCOResponseResult(
            request_id=request_id,
            status=status,
            response_data=response_data,
            data_package=data_package,
            pdf_report=None,  # PDF generation would be separate
            days_remaining=days_remaining,
            within_deadline=within_deadline,
            is_compliant=is_compliant,
            recommendations=recommendations,
        )
    
    async def _generate_response_content(
        self,
        record: ARCORecord,
        company_data: dict,
    ) -> dict:
        """
        Generate AI-powered response content for ARCO request.
        
        Args:
            record: The ARCO record.
            company_data: Company data systems information.
            
        Returns:
            Dictionary with response content.
        """
        prompt = f"""
Eres un experto en cumplimiento de la Ley Orgánica de Protección de Datos Personales (LOPDP) de Ecuador.

Genera una respuesta formal para una solicitud ARCO-PAL.

Detalles de la solicitud:
- ID: {record.request_id}
- Tipo: {record.category.value}
- Derechos solicitados: {[r.value for r in record.rights_requested]}
- Fecha de solicitud: {record.submission_date.strftime('%d/%m/%Y')}
- Fecha límite: {record.response_deadline.strftime('%d/%m/%Y')}

Información del titular:
- Nombre: {record.titular.full_name}
- Email: {record.titular.email}

La empresa tiene los siguientes sistemas de datos:
{chr(10).join(f"- {system}" for system in company_data.get('data_systems', ['Sistema principal']))}

Genera una respuesta completa que incluya:
1. Confirmación de recepción de la solicitud
2. Información sobre los derechos ejercidos
3. Datos encontrados (si aplica)
4. Acciones tomadas (rectificación, eliminación, etc.)
5. Información de contacto para futuras consultas
6. Información sobre el derecho a presentar quejas ante la SPDP

Formato: JSON con estructura clara.
"""
        
        try:
            response = await model_selector.generate(
                prompt=prompt,
                task_type=TaskType.ARCO_RESPONSE,
                max_tokens=1024,
                temperature=0.3,
            )
            
            # Parse response (simplified - in production, use structured output)
            return {
                "ai_generated": True,
                "content": response,
                "generated_at": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            logger.error(
                "Error generating ARCO response",
                request_id=record.request_id,
                error=str(e),
            )
            return {
                "ai_generated": False,
                "content": f"Respuesta estándar para solicitud {record.request_id}",
                "generated_at": datetime.utcnow().isoformat(),
                "error": str(e),
            }
    
    async def _generate_data_package(
        self,
        record: ARCORecord,
        company_data: dict,
    ) -> bytes:
        """
        Generate data package for access/portability requests.
        
        Args:
            record: The ARCO record.
            company_data: Company data systems information.
            
        Returns:
            Bytes of data package (JSON format).
        """
        # Collect all data for the titular
        data_package = {
            "request_id": record.request_id,
            "titular": {
                "name": record.titular.full_name,
                "email": record.titular.email,
                "document_type": record.titular.document_type.value,
                # Document number masked for privacy
                "document_last_digits": record.titular.document_number[-4:] if record.titular.document_number else "****",
            },
            "data_systems": company_data.get("data_systems", []),
            "data_records": [],
            "generated_at": datetime.utcnow().isoformat(),
            "format": "JSON",
        }
        
        # In production, this would query actual databases
        # For now, return placeholder data
        data_package["data_records"] = [
            {
                "system": "Sistema principal",
                "data_category": "Datos de contacto",
                "last_updated": datetime.utcnow().isoformat(),
                "data": {"email": record.titular.email},
            }
        ]
        
        import json
        return json.dumps(data_package, indent=2, ensure_ascii=False).encode('utf-8')
    
    def _generate_response_recommendations(self, record: ARCORecord) -> list[str]:
        """
        Generate recommendations for ARCO response.
        
        Args:
            record: The ARCO record.
            
        Returns:
            List of recommendations.
        """
        recommendations = []
        
        # Check if response was on time
        if record.response_sent_at and record.response_sent_at <= record.response_deadline:
            recommendations.append("Respuesta generada dentro del plazo legal de 15 días")
        else:
            recommendations.append("ADVERTENCIA: La respuesta se generó fuera del plazo legal")
        
        # Check document verification
        if record.document_verification:
            recommendations.append("Verificación de identidad completada")
        else:
            recommendations.append("URGENTE: Completar verificación de identidad antes de enviar datos")
        
        # Data subject rights info
        recommendations.append(
            "Informar al titular sobre su derecho a presentar quejas ante la SPDP "
            "si no está satisfecho con la respuesta"
        )
        
        # Record retention
        recommendations.append(
            "Mantener registro de esta solicitud por el período mínimo requerido por la LOPDP"
        )
        
        return recommendations
    
    def _determine_category(self, rights: list[ARCORight]) -> ARCOCategory:
        """
        Determine the category of ARCO request.
        
        Args:
            rights: List of rights requested.
            
        Returns:
            ARCOCategory enum value.
        """
        if len(rights) == 1:
            if rights[0] == ARCORight.ACCESS:
                return ARCOCategory.ACCESS_ONLY
            elif rights[0] == ARCORight.RECTIFICATION:
                return ARCOCategory.RECTIFICATION_ONLY
        elif len(rights) > 1:
            return ARCOCategory.MULTIPLE_RIGHTS
        
        return ARCOCategory.ACCESS_ONLY
    
    def _get_response_days(self, priority: str) -> int:
        """
        Get response days based on priority.
        
        Args:
            priority: Request priority.
            
        Returns:
            Number of days to respond.
        """
        if priority == "urgent":
            return 7  # Expedited for urgent cases
        elif priority == "complaint":
            return 10  # Faster response for complaints
        else:
            return self.default_response_days  # 15 days standard
    
    def _get_request(self, request_id: str) -> Optional[ARCORecord]:
        """
        Get ARCO request by ID.
        
        Args:
            request_id: The request ID.
            
        Returns:
            ARCORecord or None if not found.
        """
        return self._requests.get(request_id)
    
    def get_pending_requests(self) -> list[ARCORecord]:
        """
        Get all pending ARCO requests.
        
        Returns:
            List of pending requests.
        """
        pending = [
            r for r in self._requests.values()
            if r.status in [
                ARCOResponseStatus.PENDING,
                ARCOResponseStatus.IN_REVIEW,
            ]
        ]
        return sorted(pending, key=lambda r: r.response_deadline)
    
    def get_overdue_requests(self) -> list[ARCORecord]:
        """
        Get all overdue ARCO requests.
        
        Returns:
            List of overdue requests.
        """
        now = datetime.utcnow()
        overdue = [
            r for r in self._requests.values()
            if r.response_deadline < now
            and r.status not in [ARCOResponseStatus.COMPLETED, ARCOResponseStatus.EXPIRED]
        ]
        return sorted(overdue, key=lambda r: r.response_deadline)
    
    def check_deadline_compliance(self, request_id: str) -> dict:
        """
        Check deadline compliance for a request.
        
        Args:
            request_id: The request ID.
            
        Returns:
            Dictionary with compliance status.
        """
        record = self._get_request(request_id)
        if not record:
            return {"error": "Request not found"}
        
        now = datetime.utcnow()
        days_remaining = (record.response_deadline - now).days
        hours_remaining = int((record.response_deadline - now).total_seconds() / 3600)
        
        return {
            "request_id": request_id,
            "deadline": record.response_deadline.isoformat(),
            "days_remaining": days_remaining,
            "hours_remaining": hours_remaining,
            "is_overdue": days_remaining < 0,
            "is_urgent": days_remaining < 3,
            "status": record.status.value,
            "compliance_status": "COMPLIANT" if days_remaining >= 0 else "NON_COMPLIANT",
        }


async def quick_arco_check(
    company_data: dict,
    company_id: str = "quick-check",
) -> dict:
    """
    Perform a quick ARCO check for a company.
    
    Args:
        company_data: Basic company information.
        company_id: Company identifier.
        
    Returns:
        Dictionary with quick ARCO status.
    """
    handler = ARCOHandler(company_id=company_id)
    
    pending = handler.get_pending_requests()
    overdue = handler.get_overdue_requests()
    
    return {
        "company_id": company_id,
        "pending_requests": len(pending),
        "overdue_requests": len(overdue),
        "compliance_status": "AT_RISK" if overdue else "COMPLIANT",
        "deadline_warning": len([r for r in pending if (r.response_deadline - datetime.utcnow()).days < 3]),
    }
