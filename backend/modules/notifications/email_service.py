"""
Email Service Module for LOPDP Notifications.

This module handles email notifications, reminders, and alerts
for data protection compliance using SMTP and Jinja2 templates.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

import smtplib
import ssl
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional, List, Dict, Any
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import structlog


logger = structlog.get_logger(__name__)


class EmailTemplate(Enum):
    """Email template types."""
    WELCOME = "welcome"
    DPD_REMINDER = "dpd_reminder"
    GAP_ANALYSIS_COMPLETED = "gap_analysis_completed"
    ARCO_REQUEST_RECEIVED = "arco_request_received"
    ARCO_REQUEST_RESPONSE = "arco_request_response"
    CERTIFICATE_VALIDATED = "certificate_validated"
    BREACH_ALERT = "breach_alert"
    MONTHLY_REPORT = "monthly_report"
    PASSWORD_RESET = "password_reset"
    GENERAL = "general"


class EmailPriority(Enum):
    """Email priority levels."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


@dataclass
class EmailMessage:
    """Email message to be sent."""
    to_email: str
    to_name: str
    subject: str
    template: EmailTemplate
    template_data: Dict[str, Any] = field(default_factory=dict)
    priority: EmailPriority = EmailPriority.NORMAL
    attachments: List[str] = field(default_factory=list)
    cc: List[str] = field(default_factory=list)
    bcc: List[str] = field(default_factory=list)
    reply_to: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class EmailResult:
    """Result of email sending operation."""
    success: bool
    message_id: Optional[str]
    sent_at: Optional[datetime]
    error: Optional[str]
    template_used: str
    recipient: str


@dataclass
class SMTPSettings:
    """SMTP server configuration."""
    host: str
    port: int
    username: str
    password: str
    use_tls: bool = True
    use_ssl: bool = False
    timeout: int = 30
    from_email: str = ""
    from_name: str = "Ecuador Data Guard"


# Email templates (Jinja2-like placeholders)
EMAIL_TEMPLATES = {
    EmailTemplate.WELCOME: {
        "subject": "Bienvenido a Ecuador Data Guard - Complimiento LOPDP",
        "body": """
        Hola {{ name }},
        
        ¡Bienvenido a Ecuador Data Guard!
        
        Tu cuenta ha sido creada exitosamente. Ahora puedes comenzar a:
        - Realizar diagnósticos de cumplimiento LOPDP
        - Gestionar solicitudes ARCO-PAL
        - Generar registros RAT
        - Recibir alertas de cumplimiento
        
        Fecha de registro: {{ registration_date }}
        
        Si tienes alguna pregunta, no dudes en contactar a nuestro equipo.
        
        Atentamente,
        El Equipo de Ecuador Data Guard
        
        ---
        Este es un mensaje automático. Por favor no responder directamente a este email.
        """,
    },
    
    EmailTemplate.DPD_REMINDER: {
        "subject": "⚠️ URGENTE: Recordatorio de Registro DPD - Fecha límite: 31/12/2025",
        "body": """
        Hola {{ name }},
        
        {{#warning}}
        ⚠️ Esta es una notificación importante sobre el cumplimiento de la LOPDP.
        {{/warning}}
        
        Te recordamos que la Ley Orgánica de Protección de Datos Personales (LOPDP)
        requiere que las empresas designen y registren un Delegado de Protección de 
        Datos (DPD) ante la Superintendencia de Protección de Datos Personales (SPDP).
        
        📅 Fecha límite: 31 de diciembre de 2025
        
        Estado actual de tu empresa:
        - Empresa: {{ company_name }}
        - Estado DPD: {{ dpd_status }}
        - Días restantes: {{ days_remaining }}
        
        {{#action_required }}
        ACCIÓN REQUERIDA:
        1. Designar un DPD (interno o externo)
        2. Completar el registro en la SPDP
        3. Subir el certificado a Ecuador Data Guard
        
        Para completar el registro, accede a tu panel de control.
        {{/action_required }}
        
        {{^action_required }}
        Tu empresa parece tener todo en orden. Verifica que el certificado
        esté correctamente cargado en nuestro sistema.
        {{/action_required }}
        
        Este recordatorio fue generado automáticamente según las regulaciones
        de la LOPDP, Artículo 25.
        
        Atentamente,
        Sistema de Alertas - Ecuador Data Guard
        """,
    },
    
    EmailTemplate.GAP_ANALYSIS_COMPLETED: {
        "subject": "Análisis de Cumplimiento LOPDP Completado - {{ company_name }}",
        "body": """
        Hola {{ name }},
        
        Tu análisis de cumplimiento LOPDP ha sido completado.
        
        Resumen de resultados:
        - Score de cumplimiento: {{ overall_score }}%
        - Nivel: {{ compliance_level }}
        - Obligaciones evaluadas: {{ obligations_evaluated }}
        - Brechas críticas: {{ critical_gaps }}
        - Multa potencial máxima: {{ max_penalty }}
        
        {{#has_critical_gaps }}
        ⚠️ Se han identificado {{ critical_gaps }} brechas críticas que requieren
        atención inmediata.
        {{/has_critical_gaps }}
        
        Para ver el reporte completo, descarga el PDF desde tu panel de control.
        
        Recomendación: {{ main_recommendation }}
        
        Próxima revisión sugerida: {{ next_review_date }}
        
        Atentamente,
        Equipo de Ecuador Data Guard
        """,
    },
    
    EmailTemplate.ARCO_REQUEST_RECEIVED: {
        "subject": "Confirmación de Solicitud ARCO-PAL - {{ request_id }}",
        "body": """
        Hola {{ name }},
        
        Hemos recibido tu solicitud ARCO-PAL.
        
        Detalles de la solicitud:
        - ID: {{ request_id }}
        - Tipo: {{ request_type }}
        - Fecha de recepción: {{ submission_date }}
        - Fecha límite de respuesta: {{ deadline_date }}
        
        Derechos solicitados:
        {{#rights }}
        - {{ . }}
        {{/rights }}
        
        Próximos pasos:
        1. Verificaremos tu identidad
        2. Procesaremos tu solicitud
        3. Te enviaremos una respuesta dentro del plazo legal (15 días)
        
        Puedes dar seguimiento a tu solicitud desde tu panel de control.
        
        Atentamente,
        Equipo de Ecuador Data Guard
        
        ---
        Este mensaje es en respuesta a una solicitud de ejercicio de derechos
        de protección de datos personales (LOPDP Art. 44).
        """,
    },
    
    EmailTemplate.ARCO_REQUEST_RESPONSE: {
        "subject": "Respuesta a tu Solicitud ARCO-PAL - {{ request_id }}",
        "body": """
        Hola {{ name }},
        
       Hemos procesado tu solicitud ARCO-PAL.
        
        Detalles:
        - ID: {{ request_id }}
        - Tipo: {{ request_type }}
        - Estado: {{ status }}
        - Fecha de respuesta: {{ response_date }}
        
        {{#approved }}
        Tu solicitud ha sido APROBADA.
        
        {{#access_data }}
        Adjunto encontrarás los datos personales solicitados.
        {{/access_data }}
        
        {{#rectification_data }}
        Los datos han sido rectificados según tu solicitud.
        {{/rectification_data }}
        
        {{#deletion_data }}
        Los datos solicitados han sido eliminados de nuestros sistemas.
        {{/deletion_data }}
        {{/approved }}
        
        {{#partially_approved }}
        Tu solicitud ha sido PARCIALMENTE APROBADA.
        
        Motivo de la parcialidad: {{ partial_reason }}
        {{/partially_approved }}
        
        {{#denied }}
        Tu solicitud ha sido DENEGADA.
        
        Motivo: {{ denial_reason }}
        
        Si no estás de acuerdo con esta decisión, puedes presentar una
        queja ante la SPDP dentro de los plazos establecidos por la ley.
        {{/denied }}
        
        Para más información, consulta el documento adjunto o accede
        a tu panel de control.
        
        Atentamente,
        Equipo de Ecuador Data Guard
        """,
    },
    
    EmailTemplate.CERTIFICATE_VALIDATED: {
        "subject": "Certificado DPD Validado - {{ company_name }}",
        "body": """
        Hola {{ name }},
        
        Tu certificado de Delegado de Protección de Datos (DPD) ha sido validado.
        
        Detalles del certificado:
        - Empresa: {{ company_name }}
        - Número de registro: {{ certificate_number }}
        - Fecha de validación: {{ validation_date }}
        - Fecha de expiración: {{ expiry_date }}
        
        Estado: ✅ VÁLIDO
        
        El certificado ha sido registrado exitosamente ante la SPDP.
        Recuerda mantenerlo actualizado y renovar antes de su fecha de expiración.
        
        Atentamente,
        Equipo de Ecuador Data Guard
        """,
    },
    
    EmailTemplate.BREACH_ALERT: {
        "subject": "🚨 ALERTA: Notificación de Brecha de Seguridad",
        "body": """
        Hola {{ name }},
        
        ⚠️ Se ha detectado una posible brecha de seguridad que puede afectar
        datos personales.
        
        Información de la alerta:
        - Fecha de detección: {{ detection_date }}
        - Tipo de incidente: {{ incident_type }}
        - Sistemas afectados: {{ affected_systems }}
        - Posibles datos comprometidos: {{ compromised_data }}
        
        ACCIONES REQUERIDAS:
        
        1. Notificar a la SPDP dentro de 72 horas (Art. 21 LOPDP)
        2. Notificar a los titulares de datos afectados
        3. Documentar el incidente
        4. Implementar medidas de mitigación
        
        Plazo legal para notificación a SPDP: {{ spdp_deadline }}
        
        Por favor, accede inmediatamente a tu panel de control para
        gestionar esta situación.
        
        Atentamente,
        Sistema de Alertas - Ecuador Data Guard
        
        ---
        Esta es una notificación automática de seguridad.
        Por favor, tratar con urgencia.
        """,
    },
    
    EmailTemplate.MONTHLY_REPORT: {
        "subject": "Reporte Mensual de Cumplimiento LOPDP - {{ month_year }}",
        "body": """
        Hola {{ name }},
        
        Aquí está tu reporte mensual de cumplimiento LOPDP.
        
        Resumen ejecutivo:
        - Score de cumplimiento: {{ overall_score }}%
        - Cambio respecto al mes anterior: {{ score_change }}
        
        Métricas clave:
        - Solicitudes ARCO procesadas: {{ arco_processed }}
        - Brechas identificadas: {{ gaps_found }}
        - Brechas remediadas: {{ gaps_remediated }}
        - Alertas generadas: {{ alerts_generated }}
        
        Obligations con mayor riesgo:
        {{#high_risk_obligations }}
        - {{ . }}
        {{/high_risk_obligations }}
        
        Acciones recomendadas para el próximo mes:
        {{#recommended_actions }}
        {{#-index }}. {{ . }}
        {{/ -index }}
        {{/recommended_actions }}
        
        Próximos plazos importantes:
        {{#upcoming_deadlines }}
        - {{ . }}
        {{/upcoming_deadlines }}
        
        Para ver el reporte completo, accede a tu panel de control.
        
        Atentamente,
        Equipo de Ecuador Data Guard
        """,
    },
    
    EmailTemplate.PASSWORD_RESET: {
        "subject": "Restablecimiento de Contraseña - Ecuador Data Guard",
        "body": """
        Hola {{ name }},
        
        Has solicitado restablecer tu contraseña.
        
        Para continuar con el proceso, haz clic en el siguiente enlace:
        {{ reset_link }}
        
        Este enlace expirará en {{ expiration_time }}.
        
        Si no solicitaste este cambio, por favor ignora este email o
        contacta a nuestro equipo de soporte.
        
        Por seguridad, no compartas este enlace con nadie.
        
        Atentamente,
        Equipo de Ecuador Data Guard
        
        ---
        Este es un mensaje automático. Si no solicitaste restablecer tu contraseña,
        tu cuenta puede estar en riesgo. Por favor, contacta soporte inmediatamente.
        """,
    },
    
    EmailTemplate.GENERAL: {
        "subject": "{{ subject }}",
        "body": """
        Hola {{ name }},
        
        {{ message }}
        
        {{#has_link }}
        Para más información, visita: {{ link }}
        {{/has_link }}
        
        Atentamente,
        Equipo de Ecuador Data Guard
        """,
    },
}


class EmailService:
    """
    Email Service for LOPDP Notifications.
    
    This service handles sending email notifications using SMTP
    with Jinja2-like template support.
    
    Attributes:
        smtp_settings: SMTP server configuration.
        templates: Dictionary of email templates.
    """
    
    def __init__(
        self,
        smtp_settings: Optional[SMTPSettings] = None,
        templates: Optional[Dict[EmailTemplate, Dict[str, str]]] = None,
    ):
        """
        Initialize the Email Service.
        
        Args:
            smtp_settings: SMTP configuration (uses env vars if None).
            templates: Email templates (uses defaults if None).
        """
        self.smtp_settings = smtp_settings or self._load_smtp_from_env()
        self.templates = templates or EMAIL_TEMPLATES
        
        logger.info(
            "EmailService initialized",
            host=self.smtp_settings.host,
            port=self.smtp_settings.port,
        )
    
    def _load_smtp_from_env(self) -> SMTPSettings:
        """Load SMTP settings from environment variables."""
        import os
        return SMTPSettings(
            host=os.getenv("SMTP_HOST", "smtp.gmail.com"),
            port=int(os.getenv("SMTP_PORT", "587")),
            username=os.getenv("SMTP_USERNAME", ""),
            password=os.getenv("SMTP_PASSWORD", ""),
            use_tls=os.getenv("SMTP_USE_TLS", "True").lower() == "true",
            from_email=os.getenv("SMTP_FROM_EMAIL", ""),
            from_name=os.getenv("SMTP_FROM_NAME", "Ecuador Data Guard"),
        )
    
    def render_template(
        self,
        template: EmailTemplate,
        template_data: Dict[str, Any],
    ) -> tuple[str, str]:
        """
        Render an email template with data.
        
        Args:
            template: The template type.
            template_data: Data to fill in the template.
            
        Returns:
            Tuple of (subject, body).
        """
        template_content = self.templates.get(template, self.templates[EmailTemplate.GENERAL])
        
        subject = self._render_text(template_content["subject"], template_data)
        body = self._render_text(template_content["body"], template_data)
        
        return subject, body
    
    def _render_text(
        self,
        template: str,
        data: Dict[str, Any],
    ) -> str:
        """
        Render template text with data (simple Jinja2-like replacement).
        
        Args:
            template: Template string.
            data: Data dictionary.
            
        Returns:
            Rendered string.
        """
        result = template
        
        # Simple variable replacement {{ variable }}
        import re
        for key, value in data.items():
            if isinstance(value, (int, float)):
                value = f"{value:,}"
            result = re.sub(r"\{\{\s*" + key + r"\s*\}\}", str(value), result)
        
        # Handle lists with {{#items}}...{{/items}}
        list_pattern = r"\{\{#(\w+)\}\}(.*?)\{\{/\1\}\}"
        matches = re.findall(list_pattern, result, re.DOTALL)
        
        for list_key, list_content in matches:
            if list_key in data and isinstance(data[list_key], list):
                rendered_items = []
                for item in data[list_key]:
                    item_content = list_content
                    if isinstance(item, dict):
                        for k, v in item.items():
                            item_content = re.sub(
                                r"\{\{\s*" + k + r"\s*\}\}", str(v), item_content
                            )
                    else:
                        item_content = re.sub(
                            r"\{\{\s*\.\s*\}\}", str(item), item_content
                        )
                    rendered_items.append(item_content)
                result = re.sub(
                    list_pattern.replace("(", r"\(").replace(")", r"\)"),
                    "\n".join(rendered_items),
                    result,
                    flags=re.DOTALL,
                )
        
        # Handle conditionals {{#condition}}...{{/condition}}
        for key in data:
            if isinstance(data[key], bool):
                pattern = r"\{\{#(" + key + r")\}\}(.*?)\{\{/\1\}\}"
                if data[key]:
                    result = re.sub(pattern, r"\2", result, flags=re.DOTALL)
                else:
                    result = re.sub(pattern, "", result, flags=re.DOTALL)
        
        # Handle inverse conditionals {{^condition}}...{{/condition}}
        pattern = r"\{\{!(\w+)\}\}(.*?)\{\{/\1\}\}"
        matches = re.findall(pattern, result, re.DOTALL)
        for key, content in matches:
            if key in data and not data[key]:
                result = result.replace(f"{{!{key}}}" + content + f"{{/{key}}}", content)
            else:
                result = result.replace(f"{{!{key}}}" + content + f"{{/{key}}}", "")
        
        return result.strip()
    
    async def send_email(
        self,
        message: EmailMessage,
    ) -> EmailResult:
        """
        Send an email message.
        
        Args:
            message: The email message to send.
            
        Returns:
            EmailResult with sending status.
        """
        try:
            # Render template
            subject, body = self.render_template(
                message.template,
                message.template_data,
            )
            
            # Create email message
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"{self.smtp_settings.from_name} <{self.smtp_settings.from_email}>"
            msg["To"] = message.to_email
            msg["Priority"] = message.priority.value
            
            if message.cc:
                msg["Cc"] = ", ".join(message.cc)
            
            if message.reply_to:
                msg["Reply-To"] = message.reply_to
            
            # Add body
            msg.attach(MIMEText(body, "plain", "utf-8"))
            
            # Add attachments
            for attachment_path in message.attachments:
                try:
                    with open(attachment_path, "rb") as attachment:
                        part = MIMEBase("application", "octet-stream")
                        part.set_payload(attachment.read())
                        encoders.encode_base64(part)
                        part.add_header(
                            "Content-Disposition",
                            f"attachment; filename= {attachment_path.split('/')[-1]}",
                        )
                        msg.attach(part)
                except Exception as e:
                    logger.warning(
                        "Failed to attach file",
                        path=attachment_path,
                        error=str(e),
                    )
            
            # Send email
            context = ssl.create_default_context()
            
            if self.smtp_settings.use_ssl:
                with smtplib.SMTP_SSL(
                    self.smtp_settings.host,
                    self.smtp_settings.port,
                    timeout=self.smtp_settings.timeout,
                ) as server:
                    server.login(
                        self.smtp_settings.username,
                        self.smtp_settings.password,
                    )
                    server.sendmail(
                        self.smtp_settings.from_email,
                        [message.to_email] + message.cc + message.bcc,
                        msg.as_string(),
                    )
            else:
                with smtplib.SMTP(
                    self.smtp_settings.host,
                    self.smtp_settings.port,
                    timeout=self.smtp_settings.timeout,
                ) as server:
                    server.starttls(context=context)
                    server.login(
                        self.smtp_settings.username,
                        self.smtp_settings.password,
                    )
                    server.sendmail(
                        self.smtp_settings.from_email,
                        [message.to_email] + message.cc + message.bcc,
                        msg.as_string(),
                    )
            
            logger.info(
                "Email sent successfully",
                to=message.to_email,
                template=message.template.value,
            )
            
            return EmailResult(
                success=True,
                message_id=f"msg_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                sent_at=datetime.utcnow(),
                error=None,
                template_used=message.template.value,
                recipient=message.to_email,
            )
            
        except Exception as e:
            logger.error(
                "Failed to send email",
                to=message.to_email,
                template=message.template.value,
                error=str(e),
            )
            
            return EmailResult(
                success=False,
                message_id=None,
                sent_at=None,
                error=str(e),
                template_used=message.template.value,
                recipient=message.to_email,
            )
    
    async def send_welcome_email(
        self,
        to_email: str,
        to_name: str,
        registration_date: str,
    ) -> EmailResult:
        """
        Send welcome email to new user.
        
        Args:
            to_email: Recipient email.
            to_name: Recipient name.
            registration_date: Registration date string.
            
        Returns:
            EmailResult.
        """
        message = EmailMessage(
            to_email=to_email,
            to_name=to_name,
            subject="",
            template=EmailTemplate.WELCOME,
            template_data={
                "name": to_name,
                "registration_date": registration_date,
            },
        )
        
        return await self.send_email(message)
    
    async def send_dpd_reminder(
        self,
        to_email: str,
        to_name: str,
        company_name: str,
        dpd_status: str,
        days_remaining: int,
        action_required: bool,
    ) -> EmailResult:
        """
        Send DPD registration reminder.
        
        Args:
            to_email: Recipient email.
            to_name: Recipient name.
            company_name: Company name.
            dpd_status: DPD status.
            days_remaining: Days until deadline.
            action_required: Whether action is needed.
            
        Returns:
            EmailResult.
        """
        message = EmailMessage(
            to_email=to_email,
            to_name=to_name,
            subject="",
            template=EmailTemplate.DPD_REMINDER,
            template_data={
                "name": to_name,
                "company_name": company_name,
                "dpd_status": dpd_status,
                "days_remaining": days_remaining,
                "action_required": action_required,
                "warning": True,
            },
            priority=EmailPriority.HIGH if days_remaining < 30 else EmailPriority.NORMAL,
        )
        
        return await self.send_email(message)
    
    async def send_gap_analysis_completed(
        self,
        to_email: str,
        to_name: str,
        company_name: str,
        overall_score: float,
        compliance_level: str,
        obligations_evaluated: int,
        critical_gaps: int,
        max_penalty: str,
        has_critical_gaps: bool,
        main_recommendation: str,
        next_review_date: str,
    ) -> EmailResult:
        """
        Send gap analysis completion notification.
        
        Args:
            Various gap analysis results.
            
        Returns:
            EmailResult.
        """
        message = EmailMessage(
            to_email=to_email,
            to_name=to_name,
            subject="",
            template=EmailTemplate.GAP_ANALYSIS_COMPLETED,
            template_data={
                "name": to_name,
                "company_name": company_name,
                "overall_score": overall_score,
                "compliance_level": compliance_level,
                "obligations_evaluated": obligations_evaluated,
                "critical_gaps": critical_gaps,
                "max_penalty": max_penalty,
                "has_critical_gaps": has_critical_gaps,
                "main_recommendation": main_recommendation,
                "next_review_date": next_review_date,
            },
            priority=EmailPriority.HIGH if critical_gaps > 0 else EmailPriority.NORMAL,
        )
        
        return await self.send_email(message)
    
    async def send_breach_alert(
        self,
        to_email: str,
        to_name: str,
        detection_date: str,
        incident_type: str,
        affected_systems: List[str],
        compromised_data: List[str],
        spdp_deadline: str,
    ) -> EmailResult:
        """
        Send data breach alert notification.
        
        Args:
            Breach alert details.
            
        Returns:
            EmailResult.
        """
        message = EmailMessage(
            to_email=to_email,
            to_name=to_name,
            subject="",
            template=EmailTemplate.BREACH_ALERT,
            template_data={
                "name": to_name,
                "detection_date": detection_date,
                "incident_type": incident_type,
                "affected_systems": ", ".join(affected_systems),
                "compromised_data": ", ".join(compromised_data),
                "spdp_deadline": spdp_deadline,
            },
            priority=EmailPriority.URGENT,
        )
        
        return await self.send_email(message)
    
    def test_connection(self) -> tuple[bool, str]:
        """
        Test SMTP connection.
        
        Returns:
            Tuple of (success, message).
        """
        try:
            context = ssl.create_default_context()
            
            with smtplib.SMTP(
                self.smtp_settings.host,
                self.smtp_settings.port,
                timeout=10,
            ) as server:
                server.ehlo()
                if self.smtp_settings.use_tls:
                    server.starttls(context=context)
                    server.ehlo()
                server.login(
                    self.smtp_settings.username,
                    self.smtp_settings.password,
                )
            
            return True, "Conexión SMTP exitosa"
            
        except Exception as e:
            return False, f"Error de conexión: {str(e)}"


async def quick_email_test(
    smtp_settings: Optional[SMTPSettings] = None,
) -> dict:
    """
    Perform quick email service test.
    
    Args:
        smtp_settings: SMTP configuration (optional).
        
    Returns:
        Dictionary with test results.
    """
    service = EmailService(smtp_settings)
    success, message = service.test_connection()
    
    return {
        "connection_success": success,
        "connection_message": message,
        "smtp_host": service.smtp_settings.host,
        "smtp_port": service.smtp_settings.port,
        "templates_count": len(service.templates),
    }
