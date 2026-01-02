# ============================================================================
# Ecuador Data Guard - Catálogo de Obligaciones LOPDP
# ============================================================================

from enum import Enum
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime


class ObligationCategory(str, Enum):
    """Categorías de obligaciones según LOPDP"""
    GOBIERNO_DATOS = "gobierno_datos"
    DERECHOS_TITULARES = "derechos_titulares"
    SEGURIDAD = "seguridad"
    TRANSFERENCIAS = "transferencias"
    NOTIFICACIONES = "notificaciones"
    DOCUMENTACION = "documentacion"
    DELEGADO_DPD = "delegado_dpd"
    SANCIONES = "sanciones"


class RiskLevel(str, Enum):
    """Nivel de riesgo de una obligación"""
    CRITICO = "critico"     # 0.9-1.0
    ALTO = "alto"           # 0.7-0.9
    MEDIO = "medio"         # 0.4-0.7
    BAJO = "bajo"           # 0.1-0.4
    MINIMO = "minimo"       # 0.0-0.1


@dataclass
class Obligation:
    """
    Representa una obligación específica de la LOPDP.
    
    Attributes:
        obligation_id: Identificador único (ej: "DPD_REGISTRADO")
        articulo: Artículo de la ley
        descripcion: Descripción legible de la obligación
        categoria: Categoría de la obligación
        riesgo: Nivel de riesgo si no se cumple
        peso_riesgo: Valor numérico del riesgo (0.0-1.0)
        referencia: Referencias adicionales (otras leyes, resoluciones)
        multa_max: Multa máxima aplicable
        plazo_dias: Días para cumplir (si aplica)
        evidencias_requeridas: Lista de evidencias necesarias
        preguntas_evaluacion: Preguntas para evaluar cumplimiento
        recomendaciones: Recomendaciones para cumplir
    """
    obligation_id: str
    articulo: str
    descripcion: str
    categoria: ObligationCategory
    riesgo: RiskLevel
    peso_riesgo: float
    referencia: Optional[str] = None
    multa_max: Optional[str] = None
    plazo_dias: Optional[int] = None
    evidencias_requeridas: List[str] = field(default_factory=list)
    preguntas_evaluacion: List[str] = field(default_factory=list)
    recomendaciones: List[str] = field(default_factory=list)


# Catálogo completo de obligaciones LOPDP Ecuador
OBLIGACIONES_LOPDP: Dict[str, Obligation] = {
    # =========================================================================
    # GOBIERNO DE DATOS
    # =========================================================================
    
    "DPD_REGISTRADO": Obligation(
        obligation_id="DPD_REGISTRADO",
        articulo="Art. 25",
        descripcion="Registro del Delegado de Protección de Datos (DPD) ante la SPDP",
        categoria=ObligationCategory.DELEGADO_DPD,
        riesgo=RiskLevel.CRITICO,
        peso_riesgo=0.95,
        referencia="Resolución SPDP-SPD-2025-0028-R",
        multa_max="1% del volumen de negocio",
        plazo_dias=0,  # Antes del 31/12/2025
        evidencias_requeridas=[
            "Certificado de registro DPD ante SPDP",
            "Acta de designación del DPD",
            "Currículum vitae del DPD",
            "Certificaciones de formación en protección de datos"
        ],
        preguntas_evaluacion=[
            "¿Tiene la empresa un DPD designado?",
            "¿El DPD está registrado ante la SPDP?",
            "¿El DPD tiene formación adecuada en protección de datos?",
            "¿El DPD tiene independencia en sus funciones?"
        ],
        recomendaciones=[
            "Designar un DPD interno o contratar uno externo certificado",
            "Completar el registro ante la SPDP antes del 31 de diciembre de 2025",
            "Asegurar que el DPD tenga recursos suficientes",
            "Establecer canales de comunicación directos con la alta dirección"
        ]
    ),
    
    "RAT_COMPLETO": Obligation(
        obligation_id="RAT_COMPLETO",
        articulo="Art. 17",
        descripcion="Registro de Actividades de Tratamiento (RAT) completo y actualizado",
        categoria=ObligationCategory.DOCUMENTACION,
        riesgo=RiskLevel.CRITICO,
        peso_riesgo=0.90,
        referencia="Guía RAT SPDP",
        multa_max="1% del volumen de negocio",
        evidencias_requeridas=[
            "Documento RAT completo",
            "Inventario de tratamientos de datos",
            "Base legal para cada tratamiento",
            "Terceros que reciben datos"
        ],
        preguntas_evaluacion=[
            "¿Existe un RAT documentado?",
            "¿El RAT incluye todos los tratamientos de datos personales?",
            "¿El RAT está actualizado?",
            "¿Se identifican las transferencias internacionales?"
        ],
        recomendaciones=[
            "Completar el RAT con todos los tratamientos existentes",
            "Actualizar el RAT trimestralmente",
            "Incluir información detallada de cada tratamiento",
            "Documentar la base legal para cada tratamiento"
        ]
    ),
    
    "POLITICA_PRIVACIDAD": Obligation(
        obligation_id="POLITICA_PRIVACIDAD",
        articulo="Art. 6",
        descripcion="Política de Privacidad accesible y actualizada",
        categoria=ObligationCategory.GOBIERNO_DATOS,
        riesgo=RiskLevel.ALTO,
        peso_riesgo=0.80,
        multa_max="1% del volumen de negocio",
        evidencias_requeridas=[
            "Política de privacidad publicada",
            "Avisos de privacidad específicos",
            "Historial de actualizaciones"
        ],
        preguntas_evaluacion=[
            "¿Existe una política de privacidad?",
            "¿Está accesible públicamente?",
            "¿Está actualizada?",
            "¿Incluye todos los tratamientos de datos?"
        ],
        recomendaciones=[
            "Publicar política de privacidad en sitio web",
            "Actualizar al menos anualmente o ante cambios",
            "Incluir información sobre derechos ARCO",
            "Proveer avisos específicos para cada contexto"
        ]
    ),
    
    "CONSENTIMIENTO_VERIFICABLE": Obligation(
        obligation_id="CONSENTIMIENTO_VERIFICABLE",
        articulo="Art. 9",
        descripcion="Consentimiento informado, libre, específico y verificable",
        categoria=ObligationCategory.DERECHOS_TITULARES,
        riesgo=RiskLevel.ALTO,
        peso_riesgo=0.85,
        multa_max="1% del volumen de negocio",
        evidencias_requeridas=[
            "Formularios de consentimiento",
            "Logs de aceptación",
            "Mecanismos de retractación"
        ],
        preguntas_evaluacion=[
            "¿Se obtiene consentimiento antes de recopilar datos?",
            "¿El consentimiento es específico por finalidad?",
            "¿Existe mecanismo para retirar consentimiento?",
            "¿Se puede verificar el consentimiento dado?"
        ],
        recomendaciones=[
            "Implementar checkboxes diferenciados por finalidad",
            "Mantener logs de cuándo se dio el consentimiento",
            "Proveer botón fácil para retractar consentimiento",
            "No usar opt-out por defecto"
        ]
    ),
    
    # =========================================================================
    # DERECHOS DE TITULARES
    # =========================================================================
    
    "ARCO_15_DIAS": Obligation(
        obligation_id="ARCO_15_DIAS",
        articulo="Art. 44",
        descripcion="Respuesta a solicitudes ARCO en plazo de 15 días",
        categoria=ObligationCategory.DERECHOS_TITULARES,
        riesgo=RiskLevel.CRITICO,
        peso_riesgo=0.92,
        multa_max="1% del volumen de negocio",
        plazo_dias=15,
        evidencias_requeridas=[
            "Procedimiento de atención ARCO",
            "Log de solicitudes recibidas",
            "Plantillas de respuesta",
            "Medios de comunicación disponibles"
        ],
        preguntas_evaluacion=[
            "¿Existe un proceso para atender solicitudes ARCO?",
            "¿Se responden en menos de 15 días?",
            "¿Hay medios claros para presentar solicitudes?",
            "¿Se documenta cada solicitud?"
        ],
        recomendaciones=[
            "Crear formulario web para solicitudes ARCO",
            "Establecer workflow con fechas límite",
            "Capacitar al personal en atención ARCO",
            "Usar IA para generar respuestas iniciales"
        ]
    ),
    
    "PORTABILIDAD_DATOS": Obligation(
        obligation_id="PORTABILIDAD_DATOS",
        articulo="Art. 15",
        descripcion="Portabilidad de datos personales en formato estructurado",
        categoria=ObligationCategory.DERECHOS_TITULARES,
        riesgo=RiskLevel.MEDIO,
        peso_riesgo=0.55,
        evidencias_requeridas=[
            "Mecanismo de exportación de datos",
            "Formatos de exportación disponibles"
        ],
        preguntas_evaluacion=[
            "¿Se pueden exportar datos en formato legible?",
            "¿Los formatos son estándar (JSON, CSV, XML)?",
            "¿El titular puede elegir el formato?"
        ],
        recomendaciones=[
            "Implementar funcionalidad de exportación de datos",
            "Ofrecer múltiples formatos de exportación",
            "Incluir todos los datos del titular"
        ]
    ),
    
    # =========================================================================
    # SEGURIDAD
    # =========================================================================
    
    "MEDIDAS_SEGURIDAD": Obligation(
        obligation_id="MEDIDAS_SEGURIDAD",
        articulo="Art. 22-24",
        descripcion="Medidas técnicas y organizativas de seguridad adecuadas",
        categoria=ObligationCategory.SEGURIDAD,
        riesgo=RiskLevel.ALTO,
        peso_riesgo=0.82,
        referencia="Resolución SPDP-SPD-2025-0003-R",
        multa_max="1% del volumen de negocio",
        evidencias_requeridas=[
            "Documento de seguridad",
            "Políticas de acceso",
            "Registros de auditoría",
            "Certificaciones de seguridad (ISO 27001)"
        ],
        preguntas_evaluacion=[
            "¿Existen políticas de seguridad documentadas?",
            "¿Se implementan controles de acceso?",
            "¿Hay registros de auditoría?",
            "¿Se realizan pruebas de seguridad?"
        ],
        recomendaciones=[
            "Documentar medidas de seguridad implementadas",
            "Implementar control de acceso por roles",
            "Habilitar logging de todas las operaciones",
            "Realizar auditorías de seguridad periódicas"
        ]
    ),
    
    "ENCRIPTACION_DATOS": Obligation(
        obligation_id="ENCRIPTACION_DATOS",
        articulo="Art. 23",
        descripcion="Encriptación de datos personales sensibles",
        categoria=ObligationCategory.SEGURIDAD,
        riesgo=RiskLevel.ALTO,
        peso_riesgo=0.78,
        evidencias_requeridas=[
            "Política de encriptación",
            "Certificados SSL/TLS",
            "Metodología de encriptación"
        ],
        preguntas_evaluacion=[
            "¿Se encriptan datos en tránsito?",
            "¿Se encriptan datos en reposo?",
            "¿Qué algoritmos se usan?",
            "¿Se gestionan claves de forma segura?"
        ],
        recomendaciones=[
            "Usar HTTPS/TLS para datos en tránsito",
            "Encriptar bases de datos con datos sensibles",
            "Gestionar claves con hardware security modules",
            "Rotar claves periódicamente"
        ]
    ),
    
    # =========================================================================
    # NOTIFICACIONES
    # =========================================================================
    
    "NOTIFICACION_BRECHAS": Obligation(
        obligation_id="NOTIFICACION_BRECHAS",
        articulo="Art. 21",
        descripcion="Notificación de brechas de seguridad en 72 horas",
        categoria=ObligationCategory.NOTIFICACIONES,
        riesgo=RiskLevel.CRITICO,
        peso_riesgo=0.92,
        referencia="Resolución SPDP-SPD-2025-0003-R",
        multa_max="1% del volumen de negocio",
        plazo_dias=3,
        evidencias_requeridas=[
            "Plan de respuesta a incidentes",
            "Procedimiento de notificación",
            "Contactos en SPDP"
        ],
        preguntas_evaluacion=[
            "¿Existe plan de respuesta a incidentes?",
            "¿Se notifica a la SPDP dentro de 72 horas?",
            "¿Se notifica a los afectados?",
            "¿Se documentan las brechas?"
        ],
        recomendaciones=[
            "Crear plan de respuesta a incidentes de datos",
            "Establecer timeline de notificación (72h)",
            "Mantener actualizada la información de contacto SPDP",
            "Capacitar al equipo de respuesta"
        ]
    ),
    
    # =========================================================================
    # EVALUACIÓN DE IMPACTO
    # =========================================================================
    
    "EVALUACION_IMPACTO": Obligation(
        obligation_id="EVALUACION_IMPACTO",
        articulo="Art. 19",
        descripcion="Evaluación de Impacto a la Protección de Datos (EIPD) para alto riesgo",
        categoria=ObligationCategory.GOBIERNO_DATOS,
        riesgo=RiskLevel.ALTO,
        peso_riesgo=0.88,
        referencia="Resolución SPDP-SPD-2025-0003-R",
        evidencias_requeridas=[
            "EIPD documentadas",
            "Análisis de riesgos",
            "Medidas de mitigación",
            "Aprobaciones correspondientes"
        ],
        preguntas_evaluacion=[
            "¿Se han identificado tratamientos de alto riesgo?",
            "¿Se realizan EIPD para estos tratamientos?",
            "¿Se documentan los riesgos identificados?",
            "¿Se implementan medidas de mitigación?"
        ],
        recomendaciones=[
            "Realizar análisis de riesgos para todos los tratamientos",
            "Implementar EIPD para tratamientos de alto riesgo",
            "Documentar medidas de mitigación",
            "Revisar EIPD anualmente o ante cambios"
        ]
    ),
    
    # =========================================================================
    # TRANSFERENCIAS INTERNACIONALES
    # =========================================================================
    
    "TRANSFERENCIAS_LEGALES": Obligation(
        obligation_id="TRANSFERENCIAS_LEGALES",
        articulo="Art. 26-29",
        descripcion="Transferencias internacionales con garantías adecuadas",
        categoria=ObligationCategory.TRANSFERENCIAS,
        riesgo=RiskLevel.ALTO,
        peso_riesgo=0.85,
        multa_max="1% del volumen de negocio",
        evidencias_requeridas=[
            "Países de destino de transferencias",
            "Cláusulas contractuales",
            "Decisiones de adecuación",
            "Certificaciones de receptor"
        ],
        preguntas_evaluacion=[
            "¿Se realizan transferencias internacionales?",
            "¿A qué países?",
            "¿Qué garantías existen?",
            "¿Hay cláusulas contractuales estándar?"
        ],
        recomendaciones=[
            "Inventariar todas las transferencias",
            "Usar cláusulas contractuales tipo SPDP",
            "Verificar nivel de protección del país receptor",
            "Documentar bases legales para transferencias"
        ]
    ),
    
    # =========================================================================
    # COOKIES Y TECNOLOGÍAS SIMILARES
    # =========================================================================
    
    "COOKIES_CONSENTIMIENTO": Obligation(
        obligation_id="COOKIES_CONSENTIMIENTO",
        articulo="Art. 8",
        descripcion="Consentimiento informado para cookies y tecnologías similares",
        categoria=ObligationCategory.DERECHOS_TITULARES,
        riesgo=RiskLevel.MEDIO,
        peso_riesgo=0.60,
        evidencias_requeridas=[
            "Banner de cookies",
            "Política de cookies",
            "Gestor de consentimientos"
        ],
        preguntas_evaluacion=[
            "¿Se informa sobre uso de cookies?",
            "¿Se solicita consentimiento previo?",
            "¿Hay mecanismo para rechazar cookies?",
            "¿Se respetan las preferencias?"
        ],
        recomendaciones=[
            "Implementar banner de cookies con opciones claras",
            "No activar cookies hasta consentimiento positivo",
            "Proveer botón para gestionar preferencias",
            "Mantener registro de consentimientos"
        ]
    ),
    
    # =========================================================================
    # MENORES DE EDAD
    # =========================================================================
    
    "MENORES_CONSENTIMIENTO": Obligation(
        obligation_id="MENORES_CONSENTIMIENTO",
        articulo="Art. 11",
        descripcion="Consentimiento de representantes legales para menores de edad",
        categoria=ObligationCategory.DERECHOS_TITULARES,
        riesgo=RiskLevel.ALTO,
        peso_riesgo=0.75,
        evidencias_requeridas=[
            "Verificación de edad",
            "Consentimiento de padres/tutores",
            "Limitaciones de tratamiento"
        ],
        preguntas_evaluacion=[
            "¿Se verifica la edad de usuarios?",
            "¿Se obtiene consentimiento de padres para menores?",
            "¿Hay limitaciones de tratamiento para menores?"
        ],
        recomendaciones=[
            "Implementar verificación de edad",
            "Solicitar consentimiento de padres para menores de 16 años",
            "Limitar tratamiento de datos de menores",
            "No dirigir servicios a menores sin autorización"
        ]
    ),
    
    # =========================================================================
    # DEBER DE INFORMACIÓN
    # =========================================================================
    
    "AVISO_INFORMACION": Obligation(
        obligation_id="AVISO_INFORMACION",
        articulo="Art. 5",
        descripcion="Aviso de información completo y accesible",
        categoria=ObligationCategory.DERECHOS_TITULARES,
        riesgo=RiskLevel.MEDIO,
        peso_riesgo=0.65,
        multa_max="1% del volumen de negocio",
        evidencias_requeridas=[
            "Aviso de privacidad",
            "Información completa sobre tratamiento",
            "Canal de contacto"
        ],
        preguntas_evaluacion=[
            "¿Existe aviso de privacidad?",
            "¿Incluye toda la información requerida (Art. 5)?",
            "¿Es comprensible para los titulares?",
            "¿Está disponible en español?"
        ],
        recomendaciones=[
            "Incluir todos los elementos del Art. 5 LOPDP",
            "Usar lenguaje claro y accesible",
            "Proveer versiones resumidas",
            "Mantener actualizado el aviso"
        ]
    ),
}


# =============================================================================
# FUNCIONES DE UTILIDAD
# =============================================================================

def get_obligation_by_id(obligation_id: str) -> Optional[Obligation]:
    """
    Obtiene una obligación por su ID.
    
    Args:
        obligation_id: ID de la obligación
        
    Returns:
        Obligation o None si no existe
    """
    return OBLIGACIONES_LOPDP.get(obligation_id)


def get_critical_obligations() -> List[Obligation]:
    """
    Obtiene todas las obligaciones críticas (prioridad alta).
    
    Returns:
        Lista de obligaciones críticas
    """
    return [
        obs for obs in OBLIGACIONES_LOPDP.values()
    ]


def get_obligations_by_category(category: ObligationCategory) -> List[Obligation]:
    """
    Obtiene obligaciones por categoría.
    
    Args:
        category: Categoría a filtrar
        
    Returns:
        Lista de obligaciones en la categoría
    """
    return [
        obs for obs in OBLIGACIONES_LOPDP.values()
        if obs.categoria == category
    ]


def get_all_obligations() -> List[Obligation]:
    """
    Obtiene todas las obligaciones.
    
    Returns:
        Lista de todas las obligaciones
    """
    return list(OBLIGACIONES_LOPDP.values())


def get_obligations_summary() -> Dict[str, Dict[str, int]]:
    """
    Obtiene resumen de obligaciones por categoría y riesgo.
    
    Returns:
        Dict con conteos por categoría y riesgo
    """
    by_category = {}
    by_risk = {}
    
    for obs in OBLIGACIONES_LOPDP.values():
        # Por categoría
        cat = obs.categoria.value
        by_category[cat] = by_category.get(cat, 0) + 1
        
        # Por riesgo
        risk = obs.riesgo.value
        by_risk[risk] = by_risk.get(risk, 0) + 1
    
    return {
        "by_category": by_category,
        "by_risk": by_risk
    }


def calculate_average_risk() -> float:
    """
    Calcula el riesgo promedio del catálogo.
    
    Returns:
        Promedio de peso de riesgo
    """
    if not OBLIGACIONES_LOPDP:
        return 0.0
    
    total = sum(obs.peso_riesgo for obs in OBLIGACIONES_LOPDP.values())
    return round(total / len(OBLIGACIONES_LOPDP), 2)
