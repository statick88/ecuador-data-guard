"""
API Dependencies for Ecuador Data Guard.

This module contains shared dependencies for FastAPI endpoints.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from datetime import datetime, timedelta
from typing import Optional
from fastapi import Depends, HTTPException, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
import structlog


logger = structlog.get_logger(__name__)

# Security scheme
security = HTTPBearer()


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> str:
    """
    Get current user ID from JWT token.
    
    Args:
        credentials: HTTP Bearer credentials.
        
    Returns:
        User ID from token.
        
    Raises:
        HTTPException: If token is invalid or expired.
    """
    from ..config.settings import settings
    
    token = credentials.credentials
    
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing user ID",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user_id
    except JWTError as e:
        logger.warning(
            "JWT validation failed",
            error=str(e),
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_user(
    user_id: str = Depends(get_current_user_id),
) -> dict:
    """
    Get current user from database.
    
    Args:
        user_id: User ID from token.
        
    Returns:
        User object from database.
        
    Raises:
        HTTPException: If user not found.
    """
    # In production, fetch from database
    # user = await get_user_by_id(user_id)
    # if not user:
    #     raise HTTPException(
    #         status_code=status.HTTP_404_NOT_FOUND,
    #         detail="User not found",
    #     )
    
    # Placeholder return
    return {
        "id": user_id,
        "email": "user@example.com",
        "role": "EMPRESA_USER",
        "company_id": "company-123",
    }


def require_role(required_roles: list[str]):
    """
    Dependency factory for role-based access control.
    
    Args:
        required_roles: List of allowed roles.
        
    Returns:
        Dependency function.
    """
    async def role_checker(
        current_user: dict = Depends(get_current_user),
    ) -> dict:
        if current_user.get("role") not in required_roles:
            logger.warning(
                "Access denied - insufficient role",
                user_id=current_user.get("id"),
                user_role=current_user.get("role"),
                required_roles=required_roles,
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user
    
    return role_checker


# Common dependencies
require_admin = require_role(["ADMIN"])
require_dpd = require_role(["ADMIN", "DPD"])
require_company_admin = require_role(["ADMIN", "DPD", "EMPRESA_ADMIN"])
require_company_user = require_role(["ADMIN", "DPD", "EMPRESA_ADMIN", "EMPRESA_USER"])
require_consultor = require_role(["ADMIN", "DPD", "CONSULTOR"])


class PaginationParams:
    """Common pagination parameters."""
    
    def __init__(
        self,
        page: int = Query(1, ge=1, description="Page number"),
        per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    ):
        self.page = page
        self.per_page = per_page
        self.offset = (page - 1) * per_page


def get_pagination(
    params: PaginationParams = Depends(),
) -> PaginationParams:
    """
    Get pagination parameters.
    
    Args:
        params: Pagination parameters from query.
        
    Returns:
        PaginationParams with calculated offset.
    """
    return params


# Rate limiting dependency (placeholder)
async def check_rate_limit(
    current_user: dict = Depends(get_current_user),
) -> dict:
    """
    Check if user has exceeded rate limit.
    
    Args:
        current_user: Current user from token.
        
    Returns:
        User object if within limits.
        
    Raises:
        HTTPException: If rate limit exceeded.
    """
    # In production, implement with Redis
    # limit = await get_rate_limit(current_user)
    # if limit.exceeded:
    #     raise HTTPException(
    #         status_code=status.HTTP_429_TOO_MANY_REQUESTS,
    #         detail="Rate limit exceeded",
    #     )
    
    return current_user


# Company isolation dependency
async def get_company_id(
    company_id: Optional[str] = Query(None, description="Company ID"),
    current_user: dict = Depends(get_current_user),
) -> str:
    """
    Get company ID for the request.
    
    Uses the company_id from query param or the user's company.
    
    Args:
        company_id: Company ID from query parameter.
        current_user: Current user from token.
        
    Returns:
        Company ID to use for the request.
    """
    if company_id:
        return company_id
    
    # Use user's company
    user_company_id = current_user.get("company_id")
    if not user_company_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Company ID required",
        )
    
    return user_company_id
