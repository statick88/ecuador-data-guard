# ============================================================================
# Ecuador Data Guard - Role Manager
# ============================================================================

from typing import Dict, Set, List, Optional
from enum import Enum
from database.models import UserRole


class RoleManager:
    """
    Gestor de roles y permisos del sistema.
    
    Responsibilities:
    - Definir permisos por rol
    - Verificar permisos de usuario
    - Obtener permisos efectivos
    - Validar cambios de rol
    
    Usage:
        role_manager = RoleManager()
        if role_manager.has_permission(user_role, "create_diagnostics"):
            # Hacer algo
            pass
    """
    
    # Definición de permisos con descripciones
    PERMISSION_DESCRIPTIONS = {
        # Diagnósticos
        "create_diagnostics": "Crear diagnósticos de brechas",
        "view_own_diagnostics": "Ver diagnósticos propios",
        "view_all_diagnostics": "Ver todos los diagnósticos",
        "edit_diagnostics": "Editar diagnósticos",
        "delete_diagnostics": "Eliminar diagnósticos",
        
        # Reportes
        "generate_reports": "Generar reportes",
        "download_reports": "Descargar reportes",
        
        # ARCO
        "create_arco": "Crear solicitudes ARCO",
        "process_arco": "Procesar/responder solicitudes ARCO",
        "view_arco": "Ver solicitudes ARCO",
        
        # RAT
        "create_rat": "Crear registros RAT",
        "edit_rat": "Editar registros RAT",
        "view_rat": "Ver registros RAT",
        
        # Usuarios
        "manage_users": "Gestionar usuarios de la empresa",
        "invite_users": "Invitar nuevos usuarios",
        
        # Admin
        "admin_access": "Acceder a panel de administración",
        "view_statistics": "Ver estadísticas del sistema",
        
        # DPD
        "dpd_audit": "Auditar cumplimiento LOPDP",
        "dpd_certify": "Certificar DPDs",
    }
    
    # Matriz de permisos por rol
    ROLE_PERMISSIONS: Dict[UserRole, Set[str]] = {
        UserRole.ADMIN: {
            # Todos los permisos
            "create_diagnostics", "view_own_diagnostics", "view_all_diagnostics",
            "edit_diagnostics", "delete_diagnostics",
            "generate_reports", "download_reports",
            "create_arco", "process_arco", "view_arco",
            "create_rat", "edit_rat", "view_rat",
            "manage_users", "invite_users",
            "admin_access", "view_statistics",
            "dpd_audit", "dpd_certify",
        },
        UserRole.DPD: {
            "create_diagnostics", "view_own_diagnostics", "view_all_diagnostics",
            "edit_diagnostics",
            "generate_reports", "download_reports",
            "create_arco", "process_arco", "view_arco",
            "create_rat", "edit_rat", "view_rat",
            "view_statistics",
            "dpd_audit", "dpd_certify",
        },
        UserRole.EMPRESA_ADMIN: {
            "create_diagnostics", "view_own_diagnostics", "view_all_diagnostics",
            "edit_diagnostics",
            "generate_reports", "download_reports",
            "create_arco", "process_arco", "view_arco",
            "create_rat", "edit_rat", "view_rat",
            "manage_users", "invite_users",
        },
        UserRole.EMPRESA_USER: {
            "create_diagnostics", "view_own_diagnostics",
            "generate_reports", "download_reports",
            "view_arco",
            "create_rat", "view_rat",
        },
        UserRole.CONSULTOR: {
            "create_diagnostics", "view_own_diagnostics", "view_all_diagnostics",
            "edit_diagnostics",
            "generate_reports", "download_reports",
            "view_arco", "view_rat",
        },
    }
    
    # Roles que pueden crear otros usuarios
    ROLES_CAN_INVITE = {
        UserRole.ADMIN,
        UserRole.EMPRESA_ADMIN,
    }
    
    # Roles que pueden ver todos los diagnósticos
    ROLES_CAN_VIEW_ALL_DIAGNOSTICS = {
        UserRole.ADMIN,
        UserRole.DPD,
        UserRole.EMPRESA_ADMIN,
    }
    
    # Roles que pueden auditar LOPDP
    ROLES_CAN_AUDIT = {
        UserRole.ADMIN,
        UserRole.DPD,
    }
    
    # Roles que son DPDs certificados
    ROLES_CAN_BE_DPD = {
        UserRole.DPD,
    }
    
    # =====================================================================
    # PERMISSION CHECKS
    # =====================================================================
    
    def has_permission(self, role: UserRole, permission: str) -> bool:
        """
        Verifica si un rol tiene un permiso específico.
        
        Args:
            role: Rol del usuario
            permission: Permiso a verificar
            
        Returns:
            True si tiene el permiso
        """
        permissions = self.ROLE_PERMISSIONS.get(role, set())
        return permission in permissions
    
    def has_any_permission(self, role: UserRole, permissions: List[str]) -> bool:
        """
        Verifica si un rol tiene alguno de los permisos.
        
        Args:
            role: Rol del usuario
            permissions: Lista de permisos a verificar
            
        Returns:
            True si tiene al menos uno
        """
        user_permissions = self.ROLE_PERMISSIONS.get(role, set())
        return bool(user_permissions.intersection(set(permissions)))
    
    def has_all_permissions(self, role: UserRole, permissions: List[str]) -> bool:
        """
        Verifica si un rol tiene todos los permisos.
        
        Args:
            role: Rol del usuario
            permissions: Lista de permisos a verificar
            
        Returns:
            True si tiene todos
        """
        user_permissions = self.ROLE_PERMISSIONS.get(role, set())
        user_set = set(permissions)
        return user_set.issubset(user_permissions)
    
    def get_permissions(self, role: UserRole) -> Set[str]:
        """
        Obtiene todos los permisos de un rol.
        
        Args:
            role: Rol del usuario
            
        Returns:
            Set de permisos
        """
        return self.ROLE_PERMISSIONS.get(role, set()).copy()
    
    def get_permission_descriptions(self, role: UserRole) -> Dict[str, str]:
        """
        Obtiene permisos con descripciones para un rol.
        
        Args:
            role: Rol del usuario
            
        Returns:
            Dict de permiso -> descripción
        """
        permissions = self.get_permissions(role)
        return {
            perm: self.PERMISSION_DESCRIPTIONS.get(perm, "Sin descripción")
            for perm in permissions
        }
    
    # =====================================================================
    # ROLE VALIDATION
    # =====================================================================
    
    def can_invite_users(self, role: UserRole) -> bool:
        """Verifica si un rol puede invitar usuarios"""
        return role in self.ROLES_CAN_INVITE
    
    def can_view_all_diagnostics(self, role: UserRole) -> bool:
        """Verifica si un rol puede ver todos los diagnósticos"""
        return role in self.ROLES_CAN_VIEW_ALL_DIAGNOSTICS
    
    def can_audit_lopdp(self, role: UserRole) -> bool:
        """Verifica si un rol puede auditar LOPDP"""
        return role in self.ROLES_CAN_AUDIT
    
    def can_be_dpd(self, role: UserRole) -> bool:
        """Verifica si un rol puede ser DPD certificado"""
        return role in self.ROLES_CAN_BE_DPD
    
    def can_manage_company(self, role: UserRole) -> bool:
        """Verifica si un rol puede gestionar la empresa"""
        return role in {UserRole.ADMIN, UserRole.EMPRESA_ADMIN}
    
    # =====================================================================
    # ROLE HIERARCHY
    # =====================================================================
    
    def is_admin_or_higher(self, role: UserRole) -> bool:
        """Verifica si es admin o superior"""
        return role == UserRole.ADMIN
    
    def is_dpd_or_higher(self, role: UserRole) -> bool:
        """Verifica si es DPD o superior"""
        return role in {UserRole.ADMIN, UserRole.DPD}
    
    def is_empresa_admin_or_higher(self, role: UserRole) -> bool:
        """Verifica si es empresa_admin o superior"""
        return role in {UserRole.ADMIN, UserRole.DPD, UserRole.EMPRESA_ADMIN}
    
    # =====================================================================
    # UTILITY METHODS
    # =====================================================================
    
    def get_all_roles(self) -> List[UserRole]:
        """Obtiene lista de todos los roles disponibles"""
        return list(UserRole)
    
    def get_role_display_name(self, role: UserRole) -> str:
        """Obtiene nombre para mostrar del rol"""
        names = {
            UserRole.ADMIN: "Administrador",
            UserRole.DPD: "Delegado de Protección de Datos",
            UserRole.EMPRESA_ADMIN: "Administrador de Empresa",
            UserRole.EMPRESA_USER: "Usuario de Empresa",
            UserRole.CONSULTOR: "Consultor",
        }
        return names.get(role, role.value)
    
    def validate_role_change(
        self, 
        current_role: UserRole, 
        new_role: UserRole,
        is_system_admin: bool = False
    ) -> tuple[bool, str]:
        """
        Valida si se puede cambiar de rol.
        
        Args:
            current_role: Rol actual
            new_role: Rol nuevo
            is_system_admin: Si es admin del sistema
            
        Returns:
            Tuple (is_valid, error_message)
        """
        # Solo admins pueden cambiar roles (o system admin)
        if not is_system_admin:
            return False, "Solo administradores pueden cambiar roles"
        
        # No se puede degradar a sí mismo si es el único admin
        if current_role == UserRole.ADMIN and new_role != UserRole.ADMIN:
            return False, "No puedes degradar tu propio rol de administrador"
        
        return True, ""
    
    def get_role_permissions_summary(self, role: UserRole) -> dict:
        """
        Obtiene un resumen de permisos para un rol.
        
        Args:
            role: Rol del usuario
            
        Returns:
            Dict con resumen de permisos
        """
        permissions = self.get_permissions(role)
        
        # Agrupar por categoría
        categories = {
            "Diagnósticos": [p for p in permissions if "diagnostics" in p],
            "Reportes": [p for p in permissions if "reports" in p],
            "ARCO": [p for p in permissions if "arco" in p],
            "RAT": [p for p in permissions if "rat" in p],
            "Usuarios": [p for p in permissions if "users" in p],
            "Admin": [p for p in permissions if p in ["admin_access", "view_statistics", "dpd_audit", "dpd_certify"]],
        }
        
        return {
            "role": role.value,
            "role_display": self.get_role_display_name(role),
            "total_permissions": len(permissions),
            "categories": {
                cat: perms for cat, perms in categories.items() if perms
            },
            "can_invite_users": self.can_invite_users(role),
            "can_audit": self.can_audit_lopdp(role),
        }


# Instancia global del RoleManager
role_manager = RoleManager()
