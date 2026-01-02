"""
ARCO-PAL Handler Module for Data Subject Rights.

This module handles Access, Rectification, Cancellation, Opposition,
Portability, and Deletion (ARCO-PAL) requests under Ecuador's
Data Protection Law (LOPDP).

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from .arco_handler import (
    ARCOHandler,
    ARCORecord,
    ARCOResponseResult,
    ARCOTitularInfo,
    ARCODataDetail,
    ARCORight,
    ARCOCategory,
    ARCOPriority,
    ARCOResponseStatus,
    quick_arco_check,
)

__all__ = [
    "ARCOHandler",
    "ARCORecord",
    "ARCOResponseResult",
    "ARCOTitularInfo",
    "ARCODataDetail",
    "ARCORight",
    "ARCOCategory",
    "ARCOPriority",
    "ARCOResponseStatus",
    "quick_arco_check",
]
