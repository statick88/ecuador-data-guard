# ============================================================================
# Ecuador Data Guard - Authentication Dependencies
# ============================================================================

from typing import Optional, List
from enum import Enum
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from database import get_db
from database.models import User, UserRole, CompanyRateLimit
from database.schemas import TokenData
from .auth_handler import auth_handler, AuthHandler
from .role_manager import RoleManager


# Security scheme
security = HTTPBearer()


class Permission(str, Enum):
    """Permisos del sistema"""
    # Diagnósticos
    CREATE_DIAGNOSTICS = "create_diagnostics"
    VIEW_OWN_DIAGNOSTICS = "view_own_diagnostics"
    VIEW_ALL_DIAGNOSTICS = "view_all_diagnostics"
    EDIT_DIAGNOSTICS = "edit_diagnostics"
    DELETE_DIAGNOSTICS = "delete_diagnostics"
    
    # Reportes
    GENERATE_REPORTS = "generate_reports"
    DOWNLOAD_REPORTS = "download_reports"
    
    # ARCO
    CREATE_ARCO = "create_arco"
    PROCESS_ARCO = "process_arco"
    VIEW_ARCO = "view_arco"
    
    # RAT
    CREATE_RAT = "create_rat"
    EDIT_RAT = "edit_rat"
    VIEW_RAT = "view_rat"
    
    # Usuarios
    MANAGE_USERS = "manage_users"
    INVITE_USERS = "invite_users"
    
    # Admin
    ADMIN_ACCESS = "admin_access"
    VIEW_STATISTICS = "view_statistics"
    
    # DPD
    DPD_AUDIT = "dpd_audit"
    DPD_CERTIFY = "dpd_certify"


# =============================================================================
# ROLE PERMISSIONS - Matriz de permisos por rol
# =============================================================================

ROLE_PERMISSIONS = {
    UserRole.ADMIN: {
        Permission.CREATE_DIAGNOSTICS,
        Permission.VIEW_OWN_DIAGNOSTICS,
        Permission.VIEW_ALL_DIAGNOSTICS,
        Permission.EDIT_DIAGNOSTICS,
        Permission.DELETE_DIAGNOSTICS,
        Permission.GENERATE_REPORTS,
        Permission.DOWNLOAD_REPORTS,
        Permission.CREATE_ARCO,
        Permission.PROCESS_ARCO,
        Permission.VIEW_ARCO,
        Permission.CREATE_RAT,
        Permission.EDIT_RAT,
        Permission.VIEW_RAT,
        Permission.MANAGE_USERS,
        Permission.INVITE_USERS,
        Permission.ADMIN_ACCESS,
        Permission.VIEW_STATISTICS,
        Permission.DPD_AUDIT,
        Permission.DPD_CERTIFY,
    },
    UserRole.DPD: {
        Permission.CREATE_DIAGNOSTICS,
        Permission.VIEW_OWN_DIAGNOSTICS,
        Permission.VIEW_ALL_DIAGNOSTICS,
        Permission.EDIT_DIAGNOSTICS,
        Permission.GENERATE_REPORTS,
        Permission.DOWNLOAD_REPORTS,
        Permission.CREATE_ARCO,
        Permission.PROCESS_ARCO,
        Permission.VIEW_ARCO,
        Permission.CREATE_RAT,
        Permission.EDIT_RAT,
        Permission.VIEW_RAT,
        Permission.VIEW_STATISTICS,
        Permission.DPD_AUDIT,
        Permission.DPD_CERTIFY,
    },
    UserRole.EMPRESA_ADMIN: {
        Permission.CREATE_DIAGNOSTICS,
        Permission.VIEW_OWN_DIAGNOSTICS,
        Permission.VIEW_ALL_DIAGNOSTICS,
        Permission.EDIT_DIAGNOSTICS,
        Permission.GENERATE_REPORTS,
        Permission.DOWNLOAD_REPORTS,
        Permission.CREATE_ARCO,
        Permission.PROCESS_ARCO,
        Permission.VIEW_ARCO,
        Permission.CREATE_RAT,
        Permission.EDIT_RAT,
        Permission.VIEW_RAT,
        Permission.MANAGE_USERS,
        Permission.INVITE_USERS,
    },
    UserRole.EMPRESA_USER: {
        Permission.CREATE_DIAGNOSTICS,
        Permission.VIEW_OWN_DIAGNOSTICS,
        Permission.GENERATE_REPORTS,
        Permission.DOWNLOAD_REPORTS,
        Permission.VIEW_ARCO,
        Permission.CREATE_RAT,
        Permission.VIEW_RAT,
    },
    UserRole.CONSULTOR: {
        Permission.CREATE_DIAGNOSTICS,
        Permission.VIEW_OWN_DIAGNOSTICS,
        Permission.VIEW_ALL_DIAGNOSTICS,
        Permission.EDIT_DIAGNOSTICS,
        Permission.GENERATE_REPORTS,
        Permission.DOWNLOAD_REPORTS,
        Permission.VIEW_ARCO,
        Permission.VIEW_RAT,
    },
}


# =============================================================================
# DEPENDENCY FUNCTIONS
# =============================================================================

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency para obtener el usuario actual desde el token JWT.
    
    Args:
        credentials: Credenciales HTTP Bearer
        db: Sesión de base de datos
        
    Returns:
        Usuario autenticado
        
    Raises:
        HTTPException: Si el token es inválido o el usuario no existe
    """
    token = credentials.credentials
    
    # Decodificar token
    token_data = auth_handler.decode_token(token, expected_type="access")
    
    # Buscar usuario en base de datos
    user = db.query(User).filter(User.id == int(token_data.sub)).first()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.activo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario inactivo",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency para verificar que el usuario esté activo.
    
    Args:
        current_user: Usuario actual (de get_current_user)
        
    Returns:
        Usuario activo
        
    Raises:
        HTTPException: Si el usuario está inactivo
    """
    if not current_user.activo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario inactivo",
        )
    return current_user


def require_role(*allowed_roles: UserRole):
    """
    Factory dependency para requerir roles específicos.
    
    Args:
        allowed_roles: Roles permitidos
        
    Returns:
        Dependency function
    """
    async def role_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Se requiere uno de los siguientes roles: {[r.value for r in allowed_roles]}",
            )
        return current_user
    
    return role_checker


def require_permission(*required_permissions: Permission):
    """
    Factory dependency para requerir permisos específicos.
    
    Args:
        required_permissions: Permisos requeridos
        
    Returns:
        Dependency function
    """
    async def permission_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:
        user_permissions = ROLE_PERMISSIONS.get(current_user.role, set())
        
        for perm in required_permissions:
            if perm not in user_permissions:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"No tienes el permiso '{perm.value}' requerido para esta acción",
                )
        
        return current_user
    
    return permission_checker


# =============================================================================
# CONVENIENCE DEPENDENCIES
# =============================================================================

# Requiere rol admin
require_admin = require_role(UserRole.ADMIN)

# Requiere rol DPD o Admin
require_dpd_or_admin = require_role(UserRole.DPD, UserRole.ADMIN)

# Requiere rol Empresa Admin, DPD o Admin
require_empresa_or_dpd = require_role(
    UserRole.EMPRESA_ADMIN, 
    UserRole.DPD, 
    UserRole.ADMIN
)

# Requiere cualquier usuario autenticado
require_any_authenticated = get_current_user


class RateLimitExceeded(HTTPException):
    """Excepción para límite de tasa excedido"""
    def __init__(self, detail: str = "Rate limit exceeded"):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=detail,
            headers={"Retry-After": "60"}
        )


def require_permission_with_rate_limit(
    permission: Permission,
    limit: int = 100,
    window_seconds: int = 60
):
    """
    Factory dependency que combina permiso con rate limiting.
    
    Args:
        permission: Permiso requerido
        limit: Número máximo de solicitudes
        window_seconds: Ventana de tiempo en segundos
        
    Returns:
        Dependency function
    """
    async def permission_rate_checker(
        request: Request,
        current_user: User = Depends(require_permission(permission))
    ) -> User:
        # Aquí implementarías el rate limiting real
        # Por ahora es un placeholder
        return current_user
    
    return permission_rate_checker
