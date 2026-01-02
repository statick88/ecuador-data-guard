# ============================================================================
# Ecuador Data Guard - Database Models
# ============================================================================

from enum import Enum as PyEnum
from datetime import datetime, date
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, 
    ForeignKey, Enum, Float, Date, JSON, Index, CheckConstraint
)
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func

from .. import Base


# =============================================================================
# ENUMS
# =============================================================================

class UserRole(str, PyEnum):
    """Roles del sistema según Resolución SPDP-SPD-2025-0028-R"""
    ADMIN = "admin"
    DPD = "dpd"
    EMPRESA_ADMIN = "empresa_admin"
    EMPRESA_USER = "empresa_user"
    CONSULTOR = "consultor"


class DPDValidationStatus(str, PyEnum):
    """Estado de validación de certificado DPD"""
    PENDING = "pending"
    VALIDATING = "validating"
    APPROVED = "approved"
    REJECTED = "rejected"


class NotificationType(str, PyEnum):
    """Tipo de notificación"""
    DEADLINE_REMINDER = "deadline_reminder"
    GAP_COMPLETED = "gap_completed"
    ARCO_REQUEST = "arco_request"
    RAT_UPDATED = "rat_updated"
    SYSTEM_ALERT = "system_alert"


class NotificationFrequency(str, PyEnum):
    """Frecuencia de notificaciones"""
    IMMEDIATE = "immediate"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


class NotificationPriority(str, PyEnum):
    """Prioridad de notificación"""
    BAJA = "baja"
    NORMAL = "normal"
    ALTA = "alta"
    CRITICA = "critica"


# =============================================================================
# MODELOS PRINCIPALES
# =============================================================================

class Company(Base):
    """Modelo de empresa/organización"""
    __tablename__ = "companies"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Información básica
    nombre = Column(String(255), nullable=False, index=True)
    ruc = Column(String(13), unique=True, nullable=False, index=True)
    sector = Column(String(100))
    tamano = Column(String(50))
    
    # Datos financieros
    volumen_negocio_anual = Column(Float)
    num_empleados = Column(Integer)
    
    # Datos de contacto
    direccion = Column(Text)
    ciudad = Column(String(100))
    provincia = Column(String(100))
    telefono = Column(String(20))
    email_contacto = Column(String(255))
    
    # Datos del DPD
    tiene_dpd = Column(Boolean, default=False)
    dpd_registro_fecha = Column(Date)
    
    # Plan y límites
    plan = Column(String(50), default="basic")
    max_users = Column(Integer, default=5)
    
    # Auditoría
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    actualizado_en = Column(DateTime(timezone=True), onupdate=func.now())
    activo = Column(Boolean, default=True)
    
    # Relaciones
    users = relationship("User", back_populates="company", cascade="all, delete-orphan")
    gap_analyses = relationship("GapAnalysis", back_populates="company", cascade="all, delete-orphan")
    arco_requests = relationship("ARCORequest", back_populates="company", cascade="all, delete-orphan")
    rat_registries = relationship("RATRegistry", back_populates="company", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="company", cascade="all, delete-orphan")
    rate_limits = relationship("CompanyRateLimit", back_populates="company", uselist=False)
    
    def __repr__(self):
        return f"<Company(id={self.id}, nombre={self.nombre}, ruc={self.ruc})>"


class User(Base):
    """Modelo de usuario del sistema"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Autenticación
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    
    # Información personal
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    telefono = Column(String(20))
    
    # Roles y permisos
    role = Column(Enum(UserRole), nullable=False, default=UserRole.EMPRESA_USER, index=True)
    
    # Relación con empresa
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True, index=True)
    company = relationship("Company", back_populates="users")
    
    # Datos específicos para DPD
    es_dpd_certificado = Column(Boolean, default=False)
    dpd_registro_spdp = Column(String(50))
    dpd_fecha_certificacion = Column(Date)
    
    # Estado
    activo = Column(Boolean, default=True)
    email_verificado = Column(Boolean, default=False)
    email_verification_token = Column(String(255))
    
    # Preferencias de notificación
    notificaciones_email = Column(Boolean, default=True)
    notificaciones_push = Column(Boolean, default=True)
    frecuencia_notificaciones = Column(Enum(NotificationFrequency), default=NotificationFrequency.IMMEDIATE)
    
    # Auditoría
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    ultimo_acceso = Column(DateTime(timezone=True))
    ultimo_acceso_ip = Column(String(50))
    
    # Relaciones
    gap_analyses = relationship("GapAnalysis", back_populates="created_by")
    dpd_certificates = relationship("DPDCertificate", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    usage_logs = relationship("UsageLog", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"


class DPDCertificate(Base):
    """Modelo de certificados DPD para validación"""
    __tablename__ = "dpd_certificates"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Usuario que sube el certificado
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    user = relationship("User", back_populates="dpd_certificates")
    
    # Información del certificado
    numero_registro = Column(String(100), unique=True, nullable=False, index=True)
    fecha_emision = Column(Date, nullable=False)
    fecha_vencimiento = Column(Date)
    entidad_emisora = Column(String(255))
    
    # Archivo del certificado
    certificado_url = Column(String(500), nullable=False)
    certificado_hash = Column(String(255))
    
    # Estado de validación
    estado = Column(Enum(DPDValidationStatus), default=DPDValidationStatus.PENDING)
    notas_validacion = Column(Text)
    validado_por = Column(Integer, ForeignKey("users.id"))
    fecha_validacion = Column(DateTime(timezone=True))
    
    # Auditoría
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    actualizado_en = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<DPDCertificate(id={self.id}, numero={self.numero_registro}, estado={self.estado})>"


class GapAnalysis(Base):
    """Modelo de análisis de brechas LOPDP"""
    __tablename__ = "gap_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Relaciones
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    company = relationship("Company", back_populates="gap_analyses")
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_by = relationship("User", back_populates="gap_analyses")
    
    # Resultados del análisis
    compliance_score = Column(Float, nullable=False)
    total_obligaciones = Column(Integer, nullable=False)
    obligaciones_cumplidas = Column(Integer, nullable=False)
    
    # Datos del análisis (JSON)
    obligations_status = Column(JSON, nullable=False)
    risk_matrix = Column(JSON, nullable=False)
    potential_fines = Column(JSON, nullable=False)
    recommendations = Column(JSON, nullable=False)
    
    # Generación de reportes
    report_markdown = Column(Text)
    report_pdf_url = Column(String(500))
    
    # Auditoría
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<GapAnalysis(id={self.id}, company_id={self.company_id}, score={self.compliance_score})>"


class ARCORequest(Base):
    """Modelo de solicitudes de derechos ARCO-PAL"""
    __tablename__ = "arco_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Relaciones
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    company = relationship("Company", back_populates="arco_requests")
    processed_by_id = Column(Integer, ForeignKey("users.id"))
    
    # Datos del solicitante
    tipo_solicitud = Column(String(20), nullable=False, index=True)  # 'acceso', 'rectificacion', 'cancelacion', 'oposicion'
    solicitante_nombre = Column(String(255), nullable=False)
    solicitante_identificacion = Column(String(20), nullable=False, index=True)
    solicitante_email = Column(String(255), nullable=False)
    solicitante_telefono = Column(String(20))
    
    # Datos de la solicitud
    descripcion = Column(Text, nullable=False)
    datos_solicitados = Column(JSON)
    evidencias_adjuntas = Column(JSON)
    
    # Estado y respuesta
    estado = Column(String(20), default="pendiente", index=True)
    fecha_recepcion = Column(DateTime(timezone=True), server_default=func.now())
    fecha_resolucion = Column(DateTime(timezone=True))
    plazo_cumplido = Column(Boolean, default=True)
    respuesta = Column(Text)
    
    # Generación de respuesta IA
    respuesta_generada_ia = Column(Text)
    respuesta_pdf_url = Column(String(500))
    
    # Auditoría
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<ARCORequest(id={self.id}, tipo={self.tipo_solicitud}, estado={self.estado})>"


class RATRegistry(Base):
    """Modelo de Registro de Actividades de Tratamiento"""
    __tablename__ = "rat_registries"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Relaciones
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    company = relationship("Company", back_populates="rat_registries")
    created_by_id = Column(Integer, ForeignKey("users.id"))
    
    # Datos del RAT
    nombre_tratamiento = Column(String(255), nullable=False, index=True)
    descripcion = Column(Text)
    
    # Categorías de datos
    tipos_datos = Column(JSON, nullable=False)
    
    # Base legal
    base_legal = Column(String(255), nullable=False)
    consentimiento_obtenido = Column(Boolean, default=False)
    
    # Transferencias
    transfieres_datos = Column(Boolean, default=False)
    paises_destino = Column(JSON)
    medidas_seguridad_transferencias = Column(Text)
    
    # Plazos de conservación
    plazo_conservacion = Column(String(100))
    criterio_eliminacion = Column(String(255))
    
    # Medidas de seguridad
    medidas_tecnicas = Column(JSON)
    medidas_organizativas = Column(JSON)
    
    # Evaluación de impacto
    requiere_evaluacion_impacto = Column(Boolean, default=False)
    evaluacion_realizada = Column(Boolean, default=False)
    
    # Auditoría
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    actualizado_en = Column(DateTime(timezone=True), onupdate=func.now())
    activo = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<RATRegistry(id={self.id}, nombre={self.nombre_tratamiento})>"


class Notification(Base):
    """Modelo de notificaciones y alertas del sistema"""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Relaciones
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    company = relationship("Company", back_populates="notifications")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    user = relationship("User", back_populates="notifications")
    
    # Tipo y contenido
    tipo = Column(Enum(NotificationType), nullable=False, index=True)
    titulo = Column(String(255), nullable=False)
    mensaje = Column(Text, nullable=False)
    datos_adicionales = Column(JSON)
    
    # Estado
    leido = Column(Boolean, default=False, index=True)
    email_enviado = Column(Boolean, default=False)
    push_enviada = Column(Boolean, default=False)
    
    # Prioridad y urgencia
    prioridad = Column(Enum(NotificationPriority), default=NotificationPriority.NORMAL)
    
    # Acción requerida
    requiere_accion = Column(Boolean, default=False)
    accion_url = Column(String(500))
    fecha_limite_accion = Column(DateTime(timezone=True))
    
    # Auditoría
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    leido_en = Column(DateTime(timezone=True))
    
    def __repr__(self):
        return f"<Notification(id={self.id}, tipo={self.tipo}, leido={self.leido})>"


class ReminderRule(Base):
    """Modelo de reglas de recordatorios automáticos"""
    __tablename__ = "reminder_rules"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Relación
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    created_by_id = Column(Integer, ForeignKey("users.id"))
    
    # Tipo de recordatorio
    tipo_recordatorio = Column(String(50), nullable=False, index=True)
    
    # Configuración
    dias_aviso = Column(Integer, nullable=False)
    frecuencia = Column(String(20), default="once")
    
    # Destinatarios
    notificar_a = Column(JSON, nullable=False)
    
    # Estado
    activo = Column(Boolean, default=True)
    ultimo_envio = Column(DateTime(timezone=True))
    proximo_envio = Column(DateTime(timezone=True))
    
    # Auditoría
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    actualizado_en = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<ReminderRule(id={self.id}, tipo={self.tipo_recordatorio})>"


class CompanyRateLimit(Base):
    """Modelo de límites de uso por empresa y plan"""
    __tablename__ = "company_rate_limits"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, unique=True, index=True)
    company = relationship("Company", back_populates="rate_limits")
    
    # Límites mensuales
    gap_analyses_per_month = Column(Integer, default=10)
    arco_requests_per_month = Column(Integer, default=50)
    rat_registries_per_month = Column(Integer, default=20)
    reports_per_month = Column(Integer, default=50)
    
    # Límites diarios (anti-abuso)
    api_calls_per_day = Column(Integer, default=1000)
    emails_per_day = Column(Integer, default=100)
    
    # Contador actual
    current_month_gap = Column(Integer, default=0)
    current_month_arco = Column(Integer, default=0)
    current_month_rat = Column(Integer, default=0)
    current_month_reports = Column(Integer, default=0)
    
    # Período de reset
    last_reset = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<CompanyRateLimit(company_id={self.company_id})>"


class UsageLog(Base):
    """Modelo de log de uso para estadísticas y facturación"""
    __tablename__ = "usage_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    user = relationship("User", back_populates="usage_logs")
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    
    # Acción registrada
    accion = Column(String(100), nullable=False, index=True)
    endpoint = Column(String(255))
    
    # Datos adicionales
    metadata = Column(JSON)
    
    # Auditoría
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<UsageLog(id={self.id}, accion={self.accion})>"


# Exportar todos los modelos
__all__ = [
    "Company",
    "User",
    "DPDCertificate",
    "GapAnalysis",
    "ARCORequest",
    "RATRegistry",
    "Notification",
    "ReminderRule",
    "CompanyRateLimit",
    "UsageLog",
    "UserRole",
    "DPDValidationStatus",
    "NotificationType",
    "NotificationFrequency",
    "NotificationPriority",
]
