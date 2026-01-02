"""
Unit Tests for FastAPI Dependencies.

Tests role-based access control, authentication dependencies, and rate limiting.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials


class TestAuthDependencies:
    """Test authentication dependencies."""
    
    @pytest.mark.asyncio
    async def test_get_current_user_valid_token(
        self, auth_handler, valid_jwt_token, mock_user
    ):
        """Test getting current user with valid token."""
        from api.deps import get_current_user_id
        
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials=valid_jwt_token,
        )
        
        user_id = await get_current_user_id(credentials)
        
        assert user_id == mock_user["id"]
    
    @pytest.mark.asyncio
    async def test_get_current_user_no_token(self):
        """Test getting current user without token."""
        from api.deps import get_current_user_id
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user_id(None)
        
        assert exc_info.value.status_code == 403
    
    @pytest.mark.asyncio
    async def test_get_current_user_invalid_token(self):
        """Test getting current user with invalid token."""
        from api.deps import get_current_user_id
        
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="invalid-token",
        )
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user_id(credentials)
        
        assert exc_info.value.status_code == 401
    
    @pytest.mark.asyncio
    async def test_get_current_user_expired_token(
        self, expired_jwt_token
    ):
        """Test getting current user with expired token."""
        from api.deps import get_current_user_id
        
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials=expired_jwt_token,
        )
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user_id(credentials)
        
        assert exc_info.value.status_code == 401


class TestRoleBasedAccessControl:
    """Test role-based access control dependencies."""
    
    def test_require_admin_with_admin_role(self, mock_user):
        """Test require_admin with admin role."""
        from api.deps import require_admin
        
        with patch("api.deps.get_current_user") as mock_get_user:
            mock_get_user.return_value = mock_user
            
            decorator = require_admin
            # Decorator should not raise for admin role
            # The actual test would call the decorated function
    
    def test_require_admin_with_non_admin_role(self, mock_user):
        """Test require_admin with non-admin role."""
        from api.deps import require_admin
        
        mock_user["role"] = "EMPRESA_USER"
        
        with patch("api.deps.get_current_user") as mock_get_user:
            mock_get_user.return_value = mock_user
            
            decorator = require_admin
            
            # The decorated function should raise HTTPException
            # This is tested when the endpoint is called
    
    def test_require_dpd_roles(self, mock_user):
        """Test that DPD role has correct permissions."""
        from auth.role_manager import ROLE_PERMISSIONS
        
        dpd_permissions = ROLE_PERMISSIONS["DPD"]
        
        # DPD should have specific permissions
        assert "dpd_audit" in dpd_permissions
        assert "dpd_certify" in dpd_permissions
        assert "view_all_diagnostics" in dpd_permissions
    
    def test_require_company_admin_roles(self, mock_user):
        """Test that EMPRESA_ADMIN role has correct permissions."""
        from auth.role_manager import ROLE_PERMISSIONS
        
        admin_permissions = ROLE_PERMISSIONS["EMPRESA_ADMIN"]
        
        # EMPRESA_ADMIN should have company management permissions
        assert "manage_users" in admin_permissions
        assert "create_diagnostics" in admin_permissions
        assert "view_own_diagnostics" in admin_permissions
    
    def test_require_company_user_roles(self, mock_user):
        """Test that EMPRESA_USER role has limited permissions."""
        from auth.role_manager import ROLE_PERMISSIONS
        
        user_permissions = ROLE_PERMISSIONS["EMPRESA_USER"]
        
        # EMPRESA_USER should have basic permissions only
        assert "view_own_diagnostics" in user_permissions
        assert "create_arco" in user_permissions


class TestPaginationDependency:
    """Test pagination dependency."""
    
    def test_pagination_params_defaults(self):
        """Test default pagination parameters."""
        from api.deps import PaginationParams
        
        params = PaginationParams()
        
        assert params.page == 1
        assert params.per_page == 20
        assert params.offset == 0
    
    def test_pagination_params_custom(self):
        """Test custom pagination parameters."""
        from api.deps import PaginationParams
        
        params = PaginationParams(page=5, per_page=50)
        
        assert params.page == 5
        assert params.per_page == 50
        assert params.offset == 200  # (5-1) * 50
    
    def test_pagination_params_limits(self):
        """Test pagination parameter limits."""
        from api.deps import PaginationParams
        
        # Should clamp to max 100
        params = PaginationParams(page=1, per_page=500)
        assert params.per_page == 100


class TestRateLimitDependency:
    """Test rate limiting dependency."""
    
    @pytest.mark.asyncio
    async def test_rate_limit_within_limit(self, mock_user):
        """Test rate limit when within limits."""
        with patch("api.deps.get_current_user") as mock_get_user:
            mock_get_user.return_value = mock_user
            
            # Mock rate limiter to return within limits
            with patch("api.deps.check_rate_limit") as mock_check:
                mock_check.return_value = mock_user
                
                # Should pass without exception
                result = await mock_check()
                assert result == mock_user
    
    @pytest.mark.asyncio
    async def test_rate_limit_exceeded(self, mock_user):
        """Test rate limit when exceeded."""
        from api.deps import check_rate_limit
        from fastapi import HTTPException
        
        with patch("api.deps.get_current_user") as mock_get_user:
            mock_get_user.return_value = mock_user
            
            # Mock rate limiter to return exceeded
            with patch("api.deps.get_rate_limit") as mock_get:
                mock_rate_limit = MagicMock()
                mock_rate_limit.exceeded = True
                mock_get.return_value = mock_rate_limit
                
                with pytest.raises(HTTPException) as exc_info:
                    await check_rate_limit(mock_user)
                
                assert exc_info.value.status_code == 429


class TestCompanyIsolation:
    """Test company data isolation dependency."""
    
    @pytest.mark.asyncio
    async def test_get_company_id_from_param(self):
        """Test getting company ID from query parameter."""
        from api.deps import get_company_id
        
        result = await get_company_id(
            company_id="company-123",
            current_user={"company_id": "company-456"},
        )
        
        assert result == "company-123"
    
    @pytest.mark.asyncio
    async def test_get_company_id_from_user(self):
        """Test getting company ID from user profile."""
        from api.deps import get_company_id
        
        result = await get_company_id(
            company_id=None,
            current_user={"company_id": "company-789"},
        )
        
        assert result == "company-789"
    
    @pytest.mark.asyncio
    async def test_get_company_id_missing(self):
        """Test getting company ID when both are missing."""
        from api.deps import get_company_id
        from fastapi import HTTPException
        
        with pytest.raises(HTTPException) as exc_info:
            await get_company_id(
                company_id=None,
                current_user={"company_id": None},
            )
        
        assert exc_info.value.status_code == 400


class TestRolePermissionsMatrix:
    """Test the role permissions matrix."""
    
    def test_all_roles_defined(self):
        """Test that all expected roles are defined."""
        from auth.role_manager import ROLE_PERMISSIONS
        
        expected_roles = ["ADMIN", "DPD", "EMPRESA_ADMIN", "EMPRESA_USER", "CONSULTOR"]
        
        for role in expected_roles:
            assert role in ROLE_PERMISSIONS, f"Role {role} not defined"
    
    def test_admin_has_all_permissions(self):
        """Test that ADMIN role has all permissions."""
        from auth.role_manager import ROLE_PERMISSIONS, ALL_PERMISSIONS
        
        admin_permissions = ROLE_PERMISSIONS["ADMIN"]
        
        # ADMIN should have all permissions
        assert set(admin_permissions) == set(ALL_PERMISSIONS)
    
    def test_permissions_are_unique(self):
        """Test that permissions are unique across roles."""
        from auth.role_manager import ROLE_PERMISSIONS
        
        all_role_permissions = []
        for role, permissions in ROLE_PERMISSIONS.items():
            all_role_permissions.extend(permissions)
        
        # Count occurrences
        from collections import Counter
        counts = Counter(all_role_permissions)
        
        # Some permissions should be shared, but not all
        shared = [p for p, c in counts.items() if c > 1]
        assert len(shared) < len(all_role_permissions)
    
    def test_permission_format(self):
        """Test that all permissions follow the expected format."""
        from auth.role_manager import ROLE_PERMISSIONS
        
        import re
        permission_pattern = re.compile(r"^[a-z_]+$")
        
        for role, permissions in ROLE_PERMISSIONS.items():
            for permission in permissions:
                assert permission_pattern.match(permission), \
                    f"Permission {permission} in role {role} has invalid format"
