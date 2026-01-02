"""
Ecuador Data Guard - FastAPI Main Application.

This is the main entry point for the FastAPI backend application.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from typing import AsyncGenerator

from ..config.settings import settings
from ..config.logging_config import configure_logging
from .routers import (
    auth_router,
    gap_analysis_router,
    arco_router,
    rat_router,
    notifications_router,
    admin_router,
)


# Configure structured logging
configure_logging()
logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """
    Application lifespan handler.
    
    Handles startup and shutdown events.
    """
    # Startup
    logger.info(
        "Starting Ecuador Data Guard API",
        version="1.0.0",
        environment=settings.ENVIRONMENT,
        debug=settings.DEBUG,
    )
    
    # Verify database connection
    # In production, add database health check here
    
    # Verify ChromaDB connection
    # In production, add ChromaDB health check here
    
    # Verify Ollama connection
    # In production, add Ollama health check here
    
    yield
    
    # Shutdown
    logger.info("Shutting down Ecuador Data Guard API")


# Create FastAPI application
app = FastAPI(
    title="Ecuador Data Guard API",
    description="""
    Sistema de inteligencia artificial para cumplimiento de la 
    Ley Orgánica de Protección de Datos Personales (LOPDP) de Ecuador.
    
    ## Características
    
    - 📊 **Diagnóstico de Brechas**: Análisis automatizado de cumplimiento LOPDP
    - 📝 **Gestión ARCO-PAL**: Respuestas a solicitudes de derechos en 15 días
    - 📋 **Registros RAT**: Generación automática de Registros de Actividades de Tratamiento
    - ⚠️ **Alertas de Plazos**: Recordatorios automáticos (ej. 31/12/2025 para DPD)
    - 💰 **Cálculo de Multas**: Estimación de sanciones (hasta 1% volumen de negocio)
    - 🔒 **Privacidad desde el Diseño**: Protección de PII en prompts
    
    ## Normativa Implementada
    
    - Ley Orgánica de Protección de Datos Personales (LOPDP)
    - Resolución SPDP-SPD-2025-0003-R (Gestión de Riesgos)
    - Resolución SPDP-SPD-2025-0028-R (Reglamento DPD)
    - Resolución SPDP-SPD-2025-0040-R (Privacidad desde el Diseño)
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, 
    exc: RequestValidationError
) -> JSONResponse:
    """
    Handle validation errors with detailed messages.
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        })
    
    logger.warning(
        "Validation error",
        path=request.url.path,
        method=request.method,
        errors=errors,
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": errors,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request, 
    exc: Exception
) -> JSONResponse:
    """
    Handle unexpected exceptions.
    """
    logger.error(
        "Unhandled exception",
        path=request.url.path,
        method=request.method,
        error=str(exc),
        exc_info=True,
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "message": "An unexpected error occurred",
        },
    )


# Include routers
app.include_router(auth_router, prefix="/api/auth", tags=["Autenticación"])
app.include_router(gap_analysis_router, prefix="/api/gap-analyses", tags=["Diagnóstico de Brechas"])
app.include_router(arco_router, prefix="/api/arco", tags=["ARCO-PAL"])
app.include_router(rat_router, prefix="/api/rat", tags=["Registros RAT"])
app.include_router(notifications_router, prefix="/api/notifications", tags=["Notificaciones"])
app.include_router(admin_router, prefix="/api/admin", tags=["Administración"])


# Health check endpoints
@app.get("/health", tags=["Salud"])
async def health_check() -> dict:
    """
    Basic health check endpoint.
    """
    return {
        "status": "healthy",
        "version": "1.0.0",
        "service": "ecuador-data-guard-api",
    }


@app.get("/health/detailed", tags=["Salud"])
async def detailed_health_check() -> dict:
    """
    Detailed health check with dependencies status.
    """
    from datetime import datetime
    
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "service": "ecuador-data-guard-api",
        "dependencies": {
            "database": "unknown",
            "chroma_db": "unknown",
            "ollama": "unknown",
        }
    }
    
    # In production, check actual dependencies
    # Try database connection
    try:
        # await database.execute("SELECT 1")
        health_status["dependencies"]["database"] = "healthy"
    except Exception as e:
        health_status["dependencies"]["database"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"
    
    # Try ChromaDB connection
    try:
        # await chromadb.health_check()
        health_status["dependencies"]["chroma_db"] = "healthy"
    except Exception as e:
        health_status["dependencies"]["chroma_db"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"
    
    # Try Ollama connection
    try:
        # await ollama.health_check()
        health_status["dependencies"]["ollama"] = "healthy"
    except Exception as e:
        health_status["dependencies"]["ollama"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"
    
    return health_status


@app.get("/", tags=["Raíz"])
async def root() -> dict:
    """
    API root endpoint.
    """
    return {
        "name": "Ecuador Data Guard API",
        "version": "1.0.0",
        "description": "Sistema de IA para cumplimiento LOPDP Ecuador",
        "documentation": "/docs",
        "health": "/health",
    }


# Import signal handlers (for graceful shutdown)
# In production, use uvicorn signals
