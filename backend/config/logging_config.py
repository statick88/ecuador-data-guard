# ============================================================================
# Ecuador Data Guard - Logging Configuration
# ============================================================================

import os
import sys
import json
import logging
from datetime import datetime
from typing import Dict, Any
import structlog


def setup_logging(
    log_level: str = None,
    log_format: str = None,
    json_logs: bool = None
) -> structlog.BoundLogger:
    """
    Configura el sistema de logging estructurado.
    
    Args:
        log_level: Nivel de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_format: Formato de logs (console, json)
        json_logs: Si True, usa formato JSON
        
    Returns:
        Logger configurado
    """
    # Valores por defecto
    log_level = log_level or os.getenv("LOG_LEVEL", "INFO")
    log_format = log_format or os.getenv("LOG_FORMAT", "console")
    json_logs = json_logs if json_logs is not None else log_format == "json"
    
    # Configurar processors de structlog
    processors = [
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
    ]
    
    if json_logs:
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.append(structlog.dev.ConsoleRenderer())
    
    # Agregar información de request si está disponible
    processors.append(_add_request_info)
    
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Configurar logging estándar
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Handler de consola
    console_handler = logging.StreamHandler(sys.stdout)
    
    if json_logs:
        console_handler.setFormatter(JsonFormatter())
    else:
        console_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            )
        )
    
    root_logger.addHandler(console_handler)
    
    # Logger específico para la aplicación
    logger = structlog.get_logger("ecuador_data_guard")
    
    return logger


def _add_request_info(logger: structlog.stdlib.BoundLogger, 
                      method: str, 
                      event: str) -> structlog.stdlib.BoundLogger:
    """
    Agrega información del request actual al log.
    
    Esta función se ejecuta en cada llamada al logger y puede agregar
    contexto adicional como ID de request, usuario, etc.
    """
    # Aquí podrías agregar request_id, user_id, etc.
    # Por ahora, solo retorna el logger sin modificación
    return logger


class JsonFormatter(logging.Formatter):
    """Formatter JSON para logs"""
    
    def format(self, record: logging.LogRecord) -> str:
        """Formatea el registro como JSON."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "name": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Agregar excepción si existe
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Agregar contexto adicional
        if hasattr(record, "extra_data"):
            log_data["context"] = record.extra_data
        
        return json.dumps(log_data)


class LoggerMixin:
    """
    Mixin para agregar logging a cualquier clase.
    
    Usage:
        class MiClase(LoggerMixin):
            def mi_metodo(self):
                self.logger.info("Mensaje de log", key="value")
    """
    
    @property
    def logger(self) -> structlog.BoundLogger:
        """Obtiene logger para la clase."""
        return structlog.get_logger(self.__class__.__name__)


def get_logger(name: str = None) -> structlog.BoundLogger:
    """
    Obtiene un logger con nombre específico.
    
    Args:
        name: Nombre del logger (opcional)
        
    Returns:
        Logger configurado
    """
    if name:
        return structlog.get_logger(name)
    return structlog.get_logger("ecuador_data_guard")


# Configuración inicial
logger = setup_logging()
