# ============================================================================
# Ecuador Data Guard - Authentication Package
# ============================================================================

from .auth_handler import AuthHandler
from .dependencies import (
    get_current_user,
    get_current_active_user,
    require_role,
    require_permission,
    require_admin,
    require_dpd_or_admin,
    require_empresa_or_dpd,
    require_any_authenticated,
    ROLE_PERMISSIONS,
)
from .role_manager import RoleManager
from .models import UserRole

__all__ = [
    "AuthHandler",
    "get_current_user",
    "get_current_active_user",
    "require_role",
    "require_permission",
    "require_admin",
    "require_dpd_or_admin",
    "require_empresa_or_dpd",
    "require_any_authenticated",
    "ROLE_PERMISSIONS",
    "RoleManager",
    "UserRole",
]
