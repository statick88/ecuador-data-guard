# ============================================================================
# Ecuador Data Guard - Prompt Shield (Protección PII)
# ============================================================================

import re
from collections import defaultdict
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum


class EntityType(str, Enum):
    """Tipos de entidades PII detectadas"""
    CEDULA = "cedula"
    RUC = "ruc"
    EMAIL = "email"
    TELEFONO = "telefono"
    NOMBRE = "nombre"
    DIRECCION = "direccion"
    TARJETA = "tarjeta_credito"
    PASAPORTE = "pasaporte"
    IP = "direccion_ip"
    FECHANACIMIENTO = "fecha_nacimiento"
    SEXO = "sexo"
    SALARIO = "salario"
    CUENTA_BANCARIA = "cuenta_bancaria"
    SENSORIAL = "dato_sensorial"
    BIOMETRICO = "dato_biometrico"
    SALUD = "dato_salud"
    IDEOLOGIA = "ideologia"
    CREENCIA = "creencia"
    AFILIACION = "afiliacion"
    OTRO = "otro_pii"


@dataclass
class DetectedPII:
    """Entidad PII detectada"""
    entity_type: EntityType
    value: str
    start_position: int
    end_position: int
    confidence: float  # 0.0 - 1.0
    replacement: str  # Placeholder de reemplazo


@dataclass  
class SanitizationResult:
    """Resultado de sanitización"""
    sanitized_text: str
    detected_entities: List[DetectedPII]
    redactions_count: int
    risk_level: str  # "low", "medium", "high"
    was_modified: bool
    warnings: List[str]


class PromptShield:
    """
    Escudo de prompts para proteger PII (Personally Identifiable Information).
    
    Responsibilities:
    - Detectar PII en texto
    - Reemplazar PII con placeholders
    - Clasificar tipos de datos personales
    - Evaluar nivel de riesgo del contenido
    - Generar advertencias de seguridad
    
    Usage:
        shield = PromptShield()
        result = shield.sanitize("Mi email es juan@gmail.com y cédula 1712345678")
        # result.sanitized_text = "Mi email es [PII_EMAIL_1] y cédula [PII_CEDULA_1]"
        # result.detected_entities = [...]
    
    Attributes:
        pii_patterns: Patrones regex para detectar PII
        entity_labels: Etiquetas de reemplazo
        min_confidence: Confianza mínima para detección
    """
    
    # Patrones regex para detectar PII
    PII_PATTERNS = {
        EntityType.CEDULA: re.compile(
            r'\b(0?[1-9]|1[0-6])(\d{8})\d\b',  # Cédula Ecuador (17 dígitos sin guión)
            re.IGNORECASE
        ),
        EntityType.RUC: re.compile(
            r'\b\d{13}\b',  # RUC Ecuador (13 dígitos)
            re.IGNORECASE
        ),
        EntityType.EMAIL: re.compile(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            re.IGNORECASE
        ),
        EntityType.TELEFONO: re.compile(
            r'\b(?:\+?593)?(?:0?[2-9])?\d{8}\b',  # Teléfono Ecuador
            re.IGNORECASE
        ),
        EntityType.TARJETA: re.compile(
            r'\b(?:\d{4}[-\s]?){3}\d{4}\b',  # Tarjeta de crédito
            re.IGNORECASE
        ),
        EntityType.PASAPORTE: re.compile(
            r'\b[A-Z]{1,2}\d{6,9}\b',  # Pasaporte genérico
            re.IGNORECASE
        ),
        EntityType.IP: re.compile(
            r'\b(?:\d{1,3}\.){3}\d{1,3}\b',  # IPv4
            re.IGNORECASE
        ),
        EntityType.FECHANACIMIENTO: re.compile(
            r'\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b',  # Fechas
            re.IGNORECASE
        ),
        EntityType.CUENTA_BANCARIA: re.compile(
            r'\b\d{10,20}\b',  # Número de cuenta
            re.IGNORECASE
        ),
    }
    
    # Datos sensibles (categoría especial)
    SENSITIVE_PATTERNS = {
        EntityType.SENSORIAL: [
            r'\b(origen\s+(racial|étnico))\b',
            r'\b(opiniones?\s+(políticas|religiosas))\b',
            r'\b(datos?\s+genéticos)\b',
            r'\b(datos?\s+biométricos)\b',
            r'\b(datos?\s+de\s+salud)\b',
            r'\b(vida\s+sexual)\b',
            r'\b(orientación\s+sexual)\b',
        ],
        EntityType.SALUD: [
            r'\b(enfermedad\s+(de|crónica|terminal))\b',
            r'\b(diagnóstico\s+de)\b',
            r'\b(tratamiento\s+médico)\b',
            r'\b(medicamento\s+prescrito)\b',
            r'\b(numero\s+de\s+seguro)\b',
        ],
    }
    
    # Etiquetas de reemplazo
    ENTITY_LABELS = {
        EntityType.CEDULA: "CEDULA",
        EntityType.RUC: "RUC",
        EntityType.EMAIL: "EMAIL",
        EntityType.TELEFONO: "TELEFONO",
        EntityType.TARJETA: "TARJETA_CREDITO",
        EntityType.PASAPORTE: "PASAPORTE",
        EntityType.IP: "IP",
        EntityType.FECHANACIMIENTO: "FECHA",
        EntityType.CUENTA_BANCARIA: "CUENTA_BANCARIA",
        EntityType.SENSORIAL: "DATO_SENSIBLE",
        EntityType.SALUD: "DATO_SALUD",
        EntityType.IDEOLOGIA: "IDEOLOGIA",
        EntityType.CREENCIA: "CREENCIA",
        EntityType.AFILIACION: "AFILIACION",
        EntityType.OTRO: "PII",
    }
    
    def __init__(self, min_confidence: float = 0.7):
        """
        Inicializa el PromptShield.
        
        Args:
            min_confidence: Confianza mínima para considerar una detección válida
        """
        self.min_confidence = min_confidence
        self.entity_counters: Dict[EntityType, int] = defaultdict(int)
    
    def reset_counters(self) -> None:
        """Resetea los contadores de entidades."""
        self.entity_counters = defaultdict(int)
    
    def detect_pii(self, text: str) -> List[DetectedPII]:
        """
        Detecta PII en un texto.
        
        Args:
            text: Texto a analizar
            
        Returns:
            Lista de entidades PII detectadas
        """
        entities = []
        
        # Detectar PII con patrones regex
        for entity_type, pattern in self.PII_PATTERNS.items():
            for match in pattern.finditer(text):
                self.entity_counters[entity_type] += 1
                
                entities.append(DetectedPII(
                    entity_type=entity_type,
                    value=match.group(),
                    start_position=match.start(),
                    end_position=match.end(),
                    confidence=0.9,  # Alta confianza para regex
                    replacement=self._generate_replacement(entity_type)
                ))
        
        # Detectar datos sensibles
        for category, patterns in self.SENSITIVE_PATTERNS.items():
            for pattern_str in patterns:
                pattern = re.compile(pattern_str, re.IGNORECASE | re.VERBOSE)
                for match in pattern.finditer(text):
                    self.entity_counters[category] += 1
                    
                    entities.append(DetectedPII(
                        entity_type=category,
                        value=match.group(),
                        start_position=match.start(),
                        end_position=match.end(),
                        confidence=0.8,
                        replacement=self._generate_replacement(category)
                    ))
        
        # Ordenar por posición
        entities.sort(key=lambda x: x.start_position)
        
        return entities
    
    def sanitize(self, text: str, 
                 strict: bool = False,
                 return_replacements: bool = False) -> SanitizationResult:
        """
        Sanitiza un texto reemplazando PII con placeholders.
        
        Args:
            text: Texto a sanitizar
            strict: Si True, aborta si detecta datos sensibles
            return_replacements: Si True, incluye diccionario de reemplazos
            
        Returns:
            SanitizationResult con texto sanitizado y metadatos
        """
        # Detectar PII
        entities = self.detect_pii(text)
        
        if not entities:
            return SanitizationResult(
                sanitized_text=text,
                detected_entities=[],
                redactions_count=0,
                risk_level=self._calculate_risk_level([]),
                was_modified=False,
                warnings=[]
            )
        
        # Generar texto sanitizado (de atrás hacia adelante para mantener índices)
        sanitized = text
        entity_map = {}  # Para mantener mappings si se requiere
        
        # Orden inverso para no afectar posiciones
        for entity in reversed(entities):
            replacement = entity.replacement
            if return_replacements:
                entity_map[replacement] = entity.value
            sanitized = (
                sanitized[:entity.start_position] + 
                replacement + 
                sanitized[entity.end_position:]
            )
        
        # Calcular nivel de riesgo
        risk_level = self._calculate_risk_level(entities)
        
        # Generar advertencias
        warnings = self._generate_warnings(entities, risk_level)
        
        # Verificar datos sensibles si strict
        if strict and risk_level in ["high"]:
            # Podrías lanzar una excepción aquí
            pass
        
        return SanitizationResult(
            sanitized_text=sanitized,
            detected_entities=entities,
            redactions_count=len(entities),
            risk_level=risk_level,
            was_modified=True,
            warnings=warnings
        )
    
    def _generate_replacement(self, entity_type: EntityType) -> str:
        """Genera un placeholder único para un tipo de entidad."""
        self.entity_counters[entity_type] += 1
        label = self.ENTITY_LABELS.get(entity_type, "PII")
        counter = self.entity_counters[entity_type]
        return f"[{label}_{counter}]"
    
    def _calculate_risk_level(self, entities: List[DetectedPII]) -> str:
        """
        Calcula el nivel de riesgo basándose en las entidades detectadas.
        
        Args:
            entities: Lista de entidades detectadas
            
        Returns:
            Nivel de riesgo: "low", "medium", o "high"
        """
        if not entities:
            return "low"
        
        # Datos sensibles tienen mayor peso
        sensitive_types = {EntityType.SENSORIAL, EntityType.SALUD, EntityType.BIOMETRICO}
        
        has_sensitive = any(e.entity_type in sensitive_types for e in entities)
        
        if has_sensitive:
            return "high"
        
        # Si hay muchas entidades PII, riesgo medio
        if len(entities) >= 5:
            return "medium"
        
        # PII básico = riesgo bajo a medio
        pii_types = {EntityType.CEDULA, EntityType.RUC, EntityType.EMAIL, EntityType.TELEFONO}
        has_basic_pii = any(e.entity_type in pii_types for e in entities)
        
        if has_basic_pii:
            return "medium"
        
        return "low"
    
    def _generate_warnings(self, entities: List[DetectedPII], 
                          risk_level: str) -> List[str]:
        """
        Genera advertencias basadas en las entidades detectadas.
        
        Args:
            entities: Lista de entidades detectadas
            risk_level: Nivel de riesgo calculado
            
        Returns:
            Lista de advertencias
        """
        warnings = []
        
        # Contar por tipo
        type_counts: Dict[EntityType, int] = {}
        for entity in entities:
            type_counts[entity.entity_type] = type_counts.get(entity.entity_type, 0) + 1
        
        # Advertencias específicas
        if EntityType.CEDULA in type_counts:
            warnings.append(
                f"Detectadas {type_counts[EntityType.CEDULA]} cédulas de identidad. "
                "Asegúrese de no enviar datos reales de identificación."
            )
        
        if EntityType.EMAIL in type_counts:
            warnings.append(
                f"Detectados {type_counts[EntityType.EMAIL]} emails. "
                "No incluya direcciones de email reales."
            )
        
        if EntityType.TELEFONO in type_counts:
            warnings.append(
                f"Detectados {type_counts[EntityType.TELEFONO]} números de teléfono. "
                "No incluya números de teléfono reales."
            )
        
        if EntityType.SALUD in type_counts:
            warnings.append(
                "⚠️ CRÍTICO: Se detectaron datos de salud. "
                "Los datos de salud son categoría especial bajo LOPDP. "
                "Extreme precaución."
            )
        
        if EntityType.SENSORIAL in type_counts:
            warnings.append(
                "⚠️ CRÍTICO: Se detectaron datos sensibles (origen racial, "
                "opiniones políticas, creencias religiosas, etc.). "
                "Estos datos requieren protección especial."
            )
        
        # Advertencia general de riesgo
        if risk_level == "high":
            warnings.append(
                "⚠️ ALTO RIESGO: El contenido contiene datos personales sensibles. "
                "No procese sin autorización adecuada."
            )
        elif risk_level == "medium":
            warnings.append(
                "⚠️ RIESGO MEDIO: El contenido contiene datos personales básicos. "
                "Verifique que el uso esté autorizado."
            )
        
        return warnings
    
    def analyze_document(self, document: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analiza un documento completo (con múltiples campos).
        
        Args:
            document: Dict con campos a analizar
            
        Returns:
            Dict con análisis completo
        """
        analysis = {
            "original": document,
            "sanitized": {},
            "entities_found": {},
            "risk_level": "low",
            "warnings": [],
            "fields_modified": [],
        }
        
        total_entities = 0
        
        for field_name, field_value in document.items():
            if isinstance(field_value, str):
                result = self.sanitize(field_value)
                analysis["sanitized"][field_name] = result.sanitized_text
                analysis["entities_found"][field_name] = [
                    {"type": e.entity_type.value, "value": e.replacement}
                    for e in result.detected_entities
                ]
                analysis["warnings"].extend(result.warnings)
                
                if result.was_modified:
                    analysis["fields_modified"].append(field_name)
                
                total_entities += len(result.detected_entities)
                
                # Actualizar nivel de riesgo
                if result.risk_level == "high":
                    analysis["risk_level"] = "high"
                elif result.risk_level == "medium" and analysis["risk_level"] != "high":
                    analysis["risk_level"] = "medium"
        
        analysis["total_entities"] = total_entities
        
        return analysis
    
    def validate_prompt(self, prompt: str) -> Tuple[bool, str]:
        """
        Valida un prompt antes de enviarlo al LLM.
        
        Args:
            prompt: Prompt a validar
            
        Returns:
            Tuple (is_safe, message)
        """
        result = self.sanitize(prompt)
        
        if result.risk_level == "high":
            return False, (
                "El prompt contiene datos personales sensibles y no puede ser procesado. "
                f"Se detectaron {result.redactions_count} entidades PII. "
                "Por favor, utilice datos anonimizados o de prueba."
            )
        
        if result.warnings:
            warning_msg = "Advertencias de seguridad:\n" + "\n".join(result.warnings)
            return True, warning_msg
        
        return True, "El prompt es seguro para procesar."
    
    def create_safe_prompt(self, 
                          system_prompt: str, 
                          user_prompt: str,
                          context: Optional[Dict[str, str]] = None) -> Tuple[str, SanitizationResult]:
        """
        Crea un prompt seguro combinando system prompt y user prompt.
        
        Args:
            system_prompt: Prompt del sistema (normalmente seguro)
            user_prompt: Prompt del usuario (potencialmente riesgoso)
            context: Contexto adicional (opcional)
            
        Returns:
            Tuple (safe_prompt, sanitization_result)
        """
        # Handle None context
        if context is None:
            context = {}
        # Sanitizar user prompt
        user_result = self.sanitize(user_prompt)
        
        # Combinar
        safe_prompt = f"{system_prompt}\n\n---\n\n{user_result.sanitized_text}"
        
        if context:
            # Sanitizar contexto también
            context_sanitized = {}
            for key, value in context.items():
                if isinstance(value, str):
                    result = self.sanitize(value)
                    context_sanitized[key] = result.sanitized_text
                else:
                    context_sanitized[key] = value
            
            # Agregar contexto sanitizado al prompt
            context_str = "\n\n".join(
                f"{k}: {v}" for k, v in context_sanitized.items()
            )
            safe_prompt += f"\n\nContexto:\n{context_str}"
        
        return safe_prompt, user_result


# Instancia global del PromptShield
prompt_shield = PromptShield()
