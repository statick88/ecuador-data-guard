"""
API Routers for Ecuador Data Guard.

This module exports all API routers.
"""

from .auth import router as auth_router
from .gap_analysis import router as gap_analysis_router
from .arco import router as arco_router
from .rat import router as rat_router
from .notifications import router as notifications_router
from .admin import router as admin_router

__all__ = [
    "auth_router",
    "gap_analysis_router",
    "arco_router",
    "rat_router",
    "notifications_router",
    "admin_router",
]
