# ============================================================================
# Ecuador Data Guard - Rate Limiting Middleware
# ============================================================================

import os
import time
from typing import Dict, Tuple, Optional
from collections import defaultdict
from fastapi import Request, HTTPException, Depends
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from database.models import User, UserRole
from database import get_db
from auth.dependencies import get_current_user


class RateLimiter:
    """
    Limitador de tasa en memoria.
    
    Responsibilities:
    - Limitar requests por usuario/IP
    - Limitar requests por endpoint específico
    - Controlar uso mensual por plan
    - Proporcionar headers de rate limiting
    
    Note:
        Para producción, usar Redis para persistencia y escalabilidad.
        Esta implementación es para desarrollo/testing.
    """
    
    # Rate limits por rol (requests por minuto)
    ROLE_RATE_LIMITS = {
        UserRole.ADMIN: int(os.getenv("RATE_LIMIT_ADMIN", "1000")),
        UserRole.DPD: int(os.getenv("RATE_LIMIT_DPD", "200")),
        UserRole.EMPRESA_ADMIN: int(os.getenv("RATE_LIMIT_EMPRESA_ADMIN", "50")),
        UserRole.EMPRESA_USER: int(os.getenv("RATE_LIMIT_EMPRESA_USER", "30")),
        UserRole.CONSULTOR: int(os.getenv("RATE_LIMIT_CONSULTOR", "100")),
    }
    
    # Rate limits por endpoint específico (requests por hora)
    ENDPOINT_RATE_LIMITS = {
        "/api/auth/login": 5,
        "/api/auth/register": 3,
        "/api/auth/forgot-password": 3,
        "/api/gap-analyses": 10,
        "/api/reports/generate": 20,
        "/api/arco/requests": 30,
        "/api/rat/registries": 20,
    }
    
    # Ventana de tiempo en segundos
    WINDOW_SECONDS = 60  # 1 minuto
    
    def __init__(self):
        # Almacén de requests: {key: [timestamps]}
        self.requests: Dict[str, list] = defaultdict(list)
        # Rate limits mensuales por empresa
        self.monthly_limits: Dict[str, dict] = {}
    
    def _get_key(self, identifier: str, endpoint: str = "") -> str:
        """Genera clave única para tracking"""
        return f"{identifier}:{endpoint}" if endpoint else identifier
    
    def _clean_old_requests(self, key: str, window: int = None) -> None:
        """Elimina requests antiguos fuera de la ventana de tiempo"""
        if window is None:
            window = self.WINDOW_SECONDS
        
        now = time.time()
        self.requests[key] = [
            ts for ts in self.requests[key]
            if ts > now - window
        ]
    
    def is_rate_limited(
        self, 
        identifier: str, 
        role: UserRole = None,
        endpoint: str = "",
        window: int = None
    ) -> Tuple[bool, Dict[str, str], int]:
        """
        Verifica si un identificador está limitado por tasa.
        
        Args:
            identifier: Identificador único (user_id o IP)
            role: Rol del usuario (para determinar límite)
            endpoint: Endpoint específico (para límites por endpoint)
            window: Ventana de tiempo en segundos
            
        Returns:
            Tuple (is_limited, headers, remaining_requests)
        """
        # Determinar límite máximo
        if role and role in self.ROLE_RATE_LIMITS:
            limit = self.ROLE_RATE_LIMITS[role]
        else:
            # Límite por defecto para IPs sin usuario
            limit = 30
        
        # Verificar límite específico por endpoint
        if endpoint and endpoint in self.ENDPOINT_RATE_LIMITS:
            limit = min(limit, self.ENDPOINT_RATE_LIMITS[endpoint])
        
        # Generar clave
        key = self._get_key(identifier, endpoint)
        
        # Limpiar requests antiguos
        self._clean_old_requests(key, window)
        
        # Contar requests actuales
        current_count = len(self.requests[key])
        remaining = max(0, limit - current_count)
        
        # Verificar límite
        is_limited = current_count >= limit
        
        # Registrar request si no está limitado
        if not is_limited:
            self.requests[key].append(time.time())
        
        # Calcular headers
        now = time.time()
        reset_time = int(now + (window or self.WINDOW_SECONDS))
        
        headers = {
            "X-RateLimit-Limit": str(limit),
            "X-RateLimit-Remaining": str(remaining),
            "X-RateLimit-Reset": str(reset_time),
        }
        
        return is_limited, headers, remaining
    
    def check_monthly_limit(
        self, 
        company_id: int, 
        resource_type: str,
        limit: int
    ) -> Tuple[bool, int]:
        """
        Verifica límite mensual por empresa.
        
        Args:
            company_id: ID de la empresa
            resource_type: Tipo de recurso (gap_analyses, arco_requests, etc.)
            limit: Límite mensual
            
        Returns:
            Tuple (is_limited, current_usage)
        """
        key = f"monthly:{company_id}:{resource_type}"
        
        # Obtener o inicializar contador
        if key not in self.monthly_limits:
            self.monthly_limits[key] = {"count": 0, "last_reset": time.time()}
        
        # Verificar si necesita reset (más de 30 días)
        now = time.time()
        if now - self.monthly_limits[key]["last_reset"] > 30 * 24 * 3600:
            self.monthly_limits[key] = {"count": 0, "last_reset": now}
        
        current = self.monthly_limits[key]["count"]
        is_limited = current >= limit
        
        return is_limited, current
    
    def increment_monthly_usage(
        self, 
        company_id: int, 
        resource_type: str
    ) -> None:
        """
        Incrementa el uso mensual.
        
        Args:
            company_id: ID de la empresa
            resource_type: Tipo de recurso
        """
        key = f"monthly:{company_id}:{resource_type}"
        
        if key in self.monthly_limits:
            self.monthly_limits[key]["count"] += 1
    
    def get_status(self, identifier: str, role: UserRole = None) -> Dict:
        """
        Obtiene estado de rate limiting para un identificador.
        
        Args:
            identifier: Identificador único
            role: Rol del usuario
            
        Returns:
            Dict con estado actual
        """
        limit = self.ROLE_RATE_LIMITS.get(role, 30)
        
        key = self._get_key(identifier)
        self._clean_old_requests(key)
        
        current = len(self.requests[key])
        
        return {
            "identifier": identifier,
            "limit": limit,
            "remaining": max(0, limit - current),
            "percentage_used": (current / limit) * 100 if limit > 0 else 0,
        }
    
    def reset(self, identifier: str = None) -> None:
        """
        Resetea contadores de un identificador o todos.
        
        Args:
            identifier: Identificador específico o None para todos
        """
        if identifier:
            keys_to_delete = [k for k in self.requests.keys() if k.startswith(identifier)]
            for k in keys_to_delete:
                del self.requests[k]
        else:
            self.requests.clear()
            self.monthly_limits.clear()


# Instancia global del rate limiter
rate_limiter = RateLimiter()


def get_rate_limit_headers(is_limited: bool, headers: Dict[str, str]) -> Dict[str, str]:
    """
    Genera headers de rate limiting.
    
    Args:
        is_limited: Si está limitado
        headers: Headers del rate limiter
        
    Returns:
        Headers para la respuesta HTTP
    """
    if is_limited:
        headers["Retry-After"] = "60"
    return headers


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Middleware de FastAPI para rate limiting.
    
    Usage:
        app.add_middleware(RateLimitMiddleware)
    """
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting para ciertos paths
        skip_paths = ["/docs", "/redoc", "/openapi.json", "/health", "/static"]
        if any(request.url.path.startswith(p) for p in skip_paths):
            return await call_next(request)
        
        # Obtener identificador (user_id o IP)
        user_id = None
        try:
            # Intentar obtener user_id del query params o header
            auth_header = request.headers.get("Authorization")
            if auth_header and auth_header.startswith("Bearer "):
                # Obtener token y decodificar (simplificado)
                token = auth_header.split(" ")[1]
                # Aquí implementarías la decodificación real
                # Por ahora, usar IP
        except Exception:
            pass
        
        # Usar IP como fallback
        client_ip = request.client.host if request.client else "unknown"
        identifier = user_id or client_ip
        
        # Verificar rate limiting
        is_limited, headers, remaining = rate_limiter.is_rate_limited(
            identifier=identifier,
            endpoint=request.url.path
        )
        
        if is_limited:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Rate limit exceeded. Please try again later.",
                    "retry_after": 60,
                },
                headers=headers
            )
        
        # Continuar con la request
        response = await call_next(request)
        
        # Agregar headers de rate limiting
        for key, value in headers.items():
            response.headers[key] = value
        
        return response


async def check_rate_limit(
    user: User = Depends(get_current_user),
    db = Depends(get_db)
) -> User:
    """
    Dependency para verificar rate limiting por usuario.
    
    Args:
        user: Usuario actual
        db: Sesión de base de datos
        
    Returns:
        Usuario si no está limitado
        
    Raises:
        HTTPException: Si está limitado
    """
    is_limited, headers, remaining = rate_limiter.is_rate_limited(
        identifier=str(user.id),
        role=user.role,
        endpoint=""  # Sin endpoint específico
    )
    
    if is_limited:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded para tu rol ({user.role.value}). "
                   f"Intenta de nuevo en un minuto.",
            headers=headers
        )
    
    return user


# Función helper para endpoints específicos
async def check_endpoint_rate_limit(
    endpoint: str,
    user: User = Depends(get_current_user)
) -> User:
    """
    Dependency para verificar rate limiting en endpoint específico.
    
    Args:
        endpoint: Path del endpoint
        user: Usuario actual
        
    Returns:
        Usuario si no está limitado
    """
    is_limited, headers, remaining = rate_limiter.is_rate_limited(
        identifier=str(user.id),
        role=user.role,
        endpoint=endpoint
    )
    
    if is_limited:
        raise HTTPException(
            status_code=429,
            detail=f"Has excedido el límite de solicitudes para este endpoint. "
                   f"Intenta de nuevo en un minuto.",
            headers=headers
        )
    
    return user
