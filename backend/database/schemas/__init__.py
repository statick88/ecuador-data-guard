# ============================================================================
# Ecuador Data Guard - Pydantic Schemas
# ============================================================================

from enum import Enum
from typing import Optional, List
from datetime import datetime, date
from pydantic import BaseModel, EmailStr, Field, validator, ConfigDict


# =============================================================================
# ENUMS (para compatibilidad con Pydantic)
# =============================================================================

class UserRole(str, Enum):
    """Roles del sistema"""
    ADMIN = "admin"
    DPD = "dpd"
    EMPRESA_ADMIN = "empresa_admin"
    EMPRESA_USER = "empresa_user"
    CONSULTOR = "consultor"


class DPDValidationStatus(str, Enum):
    """Estado de validación de certificado DPD"""
    PENDING = "pending"
    VALIDATING = "validating"
    APPROVED = "approved"
    REJECTED = "rejected"


class NotificationType(str, Enum):
    """Tipo de notificación"""
    DEADLINE_REMINDER = "deadline_reminder"
    GAP_COMPLETED = "gap_completed"
    ARCO_REQUEST = "arco_request"
    RAT_UPDATED = "rat_updated"
    SYSTEM_ALERT = "system_alert"


class NotificationFrequency(str, Enum):
    """Frecuencia de notificaciones"""
    IMMEDIATE = "immediate"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


class NotificationPriority(str, Enum):
    """Prioridad de notificación"""
    BAJA = "baja"
    NORMAL = "normal"
    ALTA = "alta"
    CRITICA = "critica"


# =============================================================================
# SCHEMAS DE AUTENTICACIÓN
# =============================================================================

class LoginRequest(BaseModel):
    """Solicitud de login"""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class LoginResponse(BaseModel):
    """Respuesta de login"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class RegisterRequest(BaseModel):
    """Solicitud de registro"""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    password_confirm: str
    nombre: str = Field(..., min_length=1, max_length=100)
    apellido: str = Field(..., min_length=1, max_length=100)
    telefono: Optional[str] = None
    role: UserRole = UserRole.EMPRESA_USER
    company_id: Optional[int] = None
    
    @validator('password_confirm')
    def passwords_match(cls, v, values):
        if 'password' in values and v != values['password']:
            raise ValueError('Las contraseñas no coinciden')
        return v


class TokenResponse(BaseModel):
    """Respuesta de token"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenData(BaseModel):
    """Datos del token JWT"""
    sub: str
    role: UserRole
    exp: int
    iat: int


class ForgotPasswordRequest(BaseModel):
    """Solicitud de recuperación de contraseña"""
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    """Solicitud de reset de contraseña"""
    token: str
    password: str = Field(..., min_length=8, max_length=128)
    password_confirm: str
    
    @validator('password_confirm')
    def passwords_match(cls, v, values):
        if 'password' in values and v != values['password']:
            raise ValueError('Las contraseñas no coinciden')
        return v


# =============================================================================
# SCHEMAS DE COMPAÑÍA
# =============================================================================

class CompanyBase(BaseModel):
    """Base schema para Company"""
    nombre: str = Field(..., min_length=1, max_length=255)
    ruc: str = Field(..., regex=r'^\d{13}$')
    sector: Optional[str] = None
    tamano: Optional[str] = None
    volumen_negocio_anual: Optional[float] = None
    num_empleados: Optional[int] = None
    direccion: Optional[str] = None
    ciudad: Optional[str] = None
    provincia: Optional[str] = None
    telefono: Optional[str] = None
    email_contacto: Optional[EmailStr] = None
    tiene_dpd: Optional[bool] = False
    dpd_registro_fecha: Optional[date] = None
    plan: Optional[str] = "basic"
    max_users: Optional[int] = 5


class CompanyCreate(CompanyBase):
    """Schema para crear Company"""
    pass


class CompanyUpdate(BaseModel):
    """Schema para actualizar Company"""
    nombre: Optional[str] = Field(None, min_length=1, max_length=255)
    sector: Optional[str] = None
    tamano: Optional[str] = None
    volumen_negocio_anual: Optional[float] = None
    num_empleados: Optional[int] = None
    direccion: Optional[str] = None
    ciudad: Optional[str] = None
    provincia: Optional[str] = None
    telefono: Optional[str] = None
    email_contacto: Optional[EmailStr] = None
    tiene_dpd: Optional[bool] = None
    dpd_registro_fecha: Optional[date] = None
    activo: Optional[bool] = None


class CompanyResponse(CompanyBase):
    """Schema de respuesta para Company"""
    id: int
    creado_en: datetime
    actualizado_en: Optional[datetime] = None
    activo: bool
    
    class Config:
        from_attributes = True


# =============================================================================
# SCHEMAS DE USUARIO
# =============================================================================

class UserBase(BaseModel):
    """Base schema para User"""
    nombre: str = Field(..., min_length=1, max_length=100)
    apellido: str = Field(..., min_length=1, max_length=100)
    telefono: Optional[str] = None
    role: UserRole = UserRole.EMPRESA_USER
    notificaciones_email: Optional[bool] = True
    notificaciones_push: Optional[bool] = True
    frecuencia_notificaciones: Optional[NotificationFrequency] = NotificationFrequency.IMMEDIATE


class UserCreate(UserBase):
    """Schema para crear User"""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    password_confirm: str
    company_id: Optional[int] = None
    
    @validator('password_confirm')
    def passwords_match(cls, v, values):
        if 'password' in values and v != values['password']:
            raise ValueError('Las contraseñas no coinciden')
        return v


class UserUpdate(BaseModel):
    """Schema para actualizar User"""
    nombre: Optional[str] = Field(None, min_length=1, max_length=100)
    apellido: Optional[str] = Field(None, min_length=1, max_length=100)
    telefono: Optional[str] = None
    notificaciones_email: Optional[bool] = None
    notificaciones_push: Optional[bool] = None
    frecuencia_notificaciones: Optional[NotificationFrequency] = None
    activo: Optional[bool] = None


class UserResponse(UserBase):
    """Schema de respuesta para User"""
    id: int
    email: EmailStr
    company_id: Optional[int] = None
    es_dpd_certificado: bool = False
    dpd_registro_spdp: Optional[str] = None
    dpd_fecha_certificacion: Optional[date] = None
    email_verificado: bool
    creado_en: datetime
    ultimo_acceso: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# =============================================================================
# SCHEMAS DE DIAGNÓSTICO DE BRECHAS
# =============================================================================

class GapAnalysisCreate(BaseModel):
    """Schema para crear Gap Analysis"""
    pass  # Se puede agregar configuración específica del análisis


class ObligationStatus(BaseModel):
    """Schema para estado de obligación"""
    obligation_id: str
    descripcion: str
    articulo: str
    cumplido: bool
    evidencia: Optional[str] = None
    nivel_riesgo: float = 0.0
    observaciones: Optional[str] = None


class RiskMatrixItem(BaseModel):
    """Schema para item de matriz de riesgos"""
    obligacion: str
    probabilidad: int
    impacto: int
    nivel_riesgo: int
    color_semaforo: str
    prioridad_correccion: str


class FineCalculation(BaseModel):
    """Schema para cálculo de multas"""
    multas_por_obligacion: dict
    total_estimado: float
    maximo_posible: float
    porcentaje_riesgo: float


class GapAnalysisResponse(BaseModel):
    """Schema de respuesta para Gap Analysis"""
    id: int
    company_id: int
    created_by_id: int
    compliance_score: float
    total_obligaciones: int
    obligaciones_cumplidas: int
    obligations_status: dict
    risk_matrix: List[RiskMatrixItem]
    potential_fines: FineCalculation
    recommendations: List[str]
    report_markdown: Optional[str] = None
    report_pdf_url: Optional[str] = None
    creado_en: datetime
    
    class Config:
        from_attributes = True


# =============================================================================
# SCHEMAS DE ARCO-PAL
# =============================================================================

class ARCORequestCreate(BaseModel):
    """Schema para crear solicitud ARCO"""
    tipo_solicitud: str = Field(..., regex=r'^(acceso|rectificacion|cancelacion|oposicion)$')
    solicitante_nombre: str = Field(..., min_length=1, max_length=255)
    solicitante_identificacion: str = Field(..., min_length=10, max_length=20)
    solicitante_email: EmailStr
    solicitante_telefono: Optional[str] = None
    descripcion: str = Field(..., min_length=10)
    datos_solicitados: Optional[dict] = None
    evidencias_adjuntas: Optional[list] = None


class ARCORequestUpdate(BaseModel):
    """Schema para actualizar solicitud ARCO"""
    estado: Optional[str] = None
    respuesta: Optional[str] = None
    plazo_cumplido: Optional[bool] = None


class ARCORequestResponse(BaseModel):
    """Schema de respuesta para ARCO Request"""
    id: int
    company_id: int
    processed_by_id: Optional[int] = None
    tipo_solicitud: str
    solicitante_nombre: str
    solicitante_identificacion: str
    solicitante_email: EmailStr
    solicitante_telefono: Optional[str] = None
    descripcion: str
    datos_solicitados: Optional[dict] = None
    evidencias_adjuntas: Optional[list] = None
    estado: str
    fecha_recepcion: datetime
    fecha_resolucion: Optional[datetime] = None
    plazo_cumplido: bool
    respuesta: Optional[str] = None
    respuesta_generada_ia: Optional[str] = None
    respuesta_pdf_url: Optional[str] = None
    creado_en: datetime
    
    class Config:
        from_attributes = True


# =============================================================================
# SCHEMAS DE RAT (REGISTRO DE ACTIVIDADES DE TRATAMIENTO)
# =============================================================================

class RATCreate(BaseModel):
    """Schema para crear RAT"""
    nombre_tratamiento: str = Field(..., min_length=1, max_length=255)
    descripcion: Optional[str] = None
    tipos_datos: list = Field(..., min_items=1)
    base_legal: str = Field(..., min_length=1, max_length=255)
    consentimiento_obtenido: bool = False
    transfieres_datos: bool = False
    paises_destino: Optional[list] = None
    medidas_seguridad_transferencias: Optional[str] = None
    plazo_conservacion: Optional[str] = None
    criterio_eliminacion: Optional[str] = None
    medidas_tecnicas: Optional[dict] = None
    medidas_organizativas: Optional[dict] = None
    requiere_evaluacion_impacto: bool = False
    evaluacion_realizada: bool = False


class RATUpdate(BaseModel):
    """Schema para actualizar RAT"""
    nombre_tratamiento: Optional[str] = Field(None, min_length=1, max_length=255)
    descripcion: Optional[str] = None
    tipos_datos: Optional[list] = None
    base_legal: Optional[str] = Field(None, min_length=1, max_length=255)
    consentimiento_obtenido: Optional[bool] = None
    transfieres_datos: Optional[bool] = None
    paises_destino: Optional[list] = None
    medidas_seguridad_transferencias: Optional[str] = None
    plazo_conservacion: Optional[str] = None
    criterio_eliminacion: Optional[str] = None
    medidas_tecnicas: Optional[dict] = None
    medidas_organizativas: Optional[dict] = None
    requiere_evaluacion_impacto: Optional[bool] = None
    evaluacion_realizada: Optional[bool] = None
    activo: Optional[bool] = None


class RATResponse(BaseModel):
    """Schema de respuesta para RAT"""
    id: int
    company_id: int
    created_by_id: Optional[int] = None
    nombre_tratamiento: str
    descripcion: Optional[str] = None
    tipos_datos: list
    base_legal: str
    consentimiento_obtenido: bool
    transfieres_datos: bool
    paises_destino: Optional[list] = None
    medidas_seguridad_transferencias: Optional[str] = None
    plazo_conservacion: Optional[str] = None
    criterio_eliminacion: Optional[str] = None
    medidas_tecnicas: Optional[dict] = None
    medidas_organizativas: Optional[dict] = None
    requiere_evaluacion_impacto: bool
    evaluacion_realizada: bool
    creado_en: datetime
    actualizado_en: Optional[datetime] = None
    activo: bool
    
    class Config:
        from_attributes = True


# =============================================================================
# SCHEMAS DE NOTIFICACIONES
# =============================================================================

class NotificationCreate(BaseModel):
    """Schema para crear notificación"""
    tipo: NotificationType
    titulo: str = Field(..., min_length=1, max_length=255)
    mensaje: str = Field(..., min_length=1)
    datos_adicionales: Optional[dict] = None
    prioridad: NotificationPriority = NotificationPriority.NORMAL
    requiere_accion: bool = False
    accion_url: Optional[str] = None
    fecha_limite_accion: Optional[datetime] = None


class NotificationUpdate(BaseModel):
    """Schema para actualizar notificación"""
    leido: Optional[bool] = None


class NotificationResponse(BaseModel):
    """Schema de respuesta para notificación"""
    id: int
    company_id: int
    user_id: int
    tipo: NotificationType
    titulo: str
    mensaje: str
    datos_adicionales: Optional[dict] = None
    leido: bool
    email_enviado: bool
    push_enviada: bool
    prioridad: NotificationPriority
    requiere_accion: bool
    accion_url: Optional[str] = None
    fecha_limite_accion: Optional[datetime] = None
    creado_en: datetime
    leido_en: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class NotificationPreferences(BaseModel):
    """Schema de preferencias de notificación"""
    notificaciones_email: bool
    notificaciones_push: bool
    frecuencia_notificaciones: NotificationFrequency


# =============================================================================
# SCHEMAS DE CERTIFICADOS DPD
# =============================================================================

class DPDCertificateCreate(BaseModel):
    """Schema para crear certificado DPD"""
    numero_registro: str = Field(..., regex=r'^DPD-EC-\d{4}-\d{6}$')
    fecha_emision: date
    fecha_vencimiento: Optional[date] = None
    entidad_emisora: Optional[str] = None


class DPDCertificateResponse(BaseModel):
    """Schema de respuesta para certificado DPD"""
    id: int
    user_id: int
    numero_registro: str
    fecha_emision: date
    fecha_vencimiento: Optional[date] = None
    entidad_emisora: Optional[str] = None
    certificado_url: str
    certificado_hash: Optional[str] = None
    estado: DPDValidationStatus
    notas_validacion: Optional[str] = None
    validado_por: Optional[int] = None
    fecha_validacion: Optional[datetime] = None
    creado_en: datetime
    actualizado_en: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# =============================================================================
# SCHEMAS PAGINADOS
# =============================================================================

class PaginatedResponse(BaseModel):
    """Schema de respuesta paginada genérica"""
    items: List
    total: int
    page: int
    per_page: int
    total_pages: int


# =============================================================================
# EXPORTAR TODOS LOS SCHEMAS
# =============================================================================

__all__ = [
    # Enums
    "UserRole",
    "DPDValidationStatus",
    "NotificationType",
    "NotificationFrequency",
    "NotificationPriority",
    # Auth
    "LoginRequest",
    "LoginResponse",
    "RegisterRequest",
    "TokenResponse",
    "TokenData",
    "ForgotPasswordRequest",
    "ResetPasswordRequest",
    # Company
    "CompanyBase",
    "CompanyCreate",
    "CompanyUpdate",
    "CompanyResponse",
    # User
    "UserBase",
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    # Gap Analysis
    "GapAnalysisCreate",
    "ObligationStatus",
    "RiskMatrixItem",
    "FineCalculation",
    "GapAnalysisResponse",
    # ARCO
    "ARCORequestCreate",
    "ARCORequestUpdate",
    "ARCORequestResponse",
    # RAT
    "RATCreate",
    "RATUpdate",
    "RATResponse",
    # Notification
    "NotificationCreate",
    "NotificationUpdate",
    "NotificationResponse",
    "NotificationPreferences",
    # DPD Certificate
    "DPDCertificateCreate",
    "DPDCertificateResponse",
    # Paginated
    "PaginatedResponse",
]
