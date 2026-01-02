"""
Normative Fetcher Module for LOPDP Compliance.

This module provides functionality to fetch, process, and index
Ecuadorian data protection regulations from SPDP.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

from .spdp_scraper import SPDPScraper, KNOWN_DOCUMENTS
from .pdf_processor import PDFProcessor, ProcessedDocument, ProcessedPage
from .chunker import DocumentChunker, DocumentChunk

__all__ = [
    "SPDPScraper",
    "KNOWN_DOCUMENTS",
    "PDFProcessor",
    "ProcessedDocument",
    "ProcessedPage",
    "DocumentChunker",
    "DocumentChunk",
]
