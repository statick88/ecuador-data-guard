"""
Handler Fixtures for Testing.

Provides mocked versions of business logic handlers
for integration tests.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

import pytest
from unittest.mock import MagicMock, AsyncMock
from datetime import datetime, timedelta


@pytest.fixture
def mock_gap_assessor():
    """Create a mock gap assessor handler."""
    assessor = MagicMock()

    # Async methods
    assessor.evaluate_obligations = AsyncMock(return_value={
        "overall_score": 0.72,
        "overall_level": "good",
        "obligations": [
            {
                "obligation_id": "DPD_REGISTRADO",
                "name": "DPD Registrado",
                "status": "compliant",
                "score": 1.0,
                "evidence_required": ["Certificado SPDP"],
            },
            {
                "obligation_id": "RAT_COMPLETO",
                "name": "RAT Completo",
                "status": "partial",
                "score": 0.5,
                "evidence_required": ["Documento RAT"],
            },
        ],
    })

    assessor.get_analysis = MagicMock(return_value={
        "analysis_id": "GA-test-123",
        "overall_score": 0.72,
        "overall_level": "good",
        "total_obligations": 15,
        "compliant_count": 8,
        "partial_count": 4,
        "non_compliant_count": 3,
    })

    assessor.list_analyses = MagicMock(return_value=[
        {"analysis_id": "GA-1", "overall_score": 0.65, "created_at": datetime.utcnow().isoformat()},
        {"analysis_id": "GA-2", "overall_score": 0.72, "created_at": datetime.utcnow().isoformat()},
    ])

    assessor.create_analysis = AsyncMock(return_value={
        "analysis_id": "GA-new-123",
        "overall_score": 0.0,
        "status": "in_progress",
    })

    return assessor


@pytest.fixture
def mock_risk_matrix():
    """Create a mock risk matrix generator."""
    matrix = MagicMock()

    matrix.generate_matrix = MagicMock(return_value={
        "risk_score": 45,
        "risk_level": "MEDIO",
        "risk_factors": [
            {"factor": "Volumetría", "score": 30, "level": "BAJO"},
            {"factor": "Sensibilidad", "score": 60, "level": "MEDIO"},
            {"factor": "Transparencia", "score": 45, "level": "MEDIO"},
        ],
        "recommendations": [
            "Implementar controles de acceso estrictos",
            "Realizar evaluación de impacto trimestral",
        ],
    })

    matrix.calculate_impact = MagicMock(return_value={
        "impact_score": 35,
        "impact_level": "BAJO",
        "affected_areas": ["confidencialidad", "disponibilidad"],
    })

    return matrix


@pytest.fixture
def mock_multas_calculator():
    """Create a mock penalties calculator."""
    calculator = MagicMock()

    calculator.calculate_penalty = MagicMock(return_value={
        "estimated_penalty": 15000.0,
        "max_penalty": 50000.0,
        "calculation_factors": {
            "volume_negocio": 1500000.0,
            "percentage": 0.01,
            "severity_multiplier": 1.0,
            "duration_days": 30,
        },
        "breakdown": {
            "base_penalty": 10000.0,
            "severity_increase": 5000.0,
            "total": 15000.0,
        },
    })

    calculator.calculate_max_penalty = MagicMock(return_value={
        "max_penalty": 50000.0,
        "volume_negocio": 5000000.0,
        "percentage": 0.01,
    })

    calculator.get_offense_categories = MagicMock(return_value=[
        {"category": "LEVE", "min_percentage": 0.001, "max_percentage": 0.005},
        {"category": "GRAVE", "min_percentage": 0.005, "max_percentage": 0.01},
        {"category": "MUY_GRAVE", "min_percentage": 0.01, "max_percentage": 0.02},
    ])

    return calculator


@pytest.fixture
def mock_arco_handler():
    """Create a mock ARCO handler."""
    handler = MagicMock()

    handler.create_request = MagicMock(return_value={
        "request_id": "ARCO-test-123",
        "status": "pending",
        "submission_date": datetime.utcnow().isoformat(),
        "response_deadline": (datetime.utcnow() + timedelta(days=15)).isoformat(),
        "right": "access",
    })

    handler.list_requests = MagicMock(return_value=[
        {
            "request_id": "ARCO-1",
            "status": "pending",
            "right": "access",
            "submission_date": datetime.utcnow().isoformat(),
        },
        {
            "request_id": "ARCO-2",
            "status": "completed",
            "right": "rectification",
            "submission_date": datetime.utcnow().isoformat(),
        },
    ])

    handler.get_request = MagicMock(return_value={
        "request_id": "ARCO-test-123",
        "status": "pending",
        "right": "access",
        "titular": {
            "name": "Carlos López",
            "email": "carlos@example.com",
            "document_type": "CEDULA",
        },
    })

    handler.process_response = AsyncMock(return_value={
        "request_id": "ARCO-test-123",
        "status": "completed",
        "response_data": {"status": "approved"},
    })

    handler.check_deadline = MagicMock(return_value={
        "request_id": "ARCO-test-123",
        "days_remaining": 7,
        "is_overdue": False,
        "urgency_level": "MEDIUM",
    })

    handler.verify_identity = MagicMock(return_value={
        "verified": True,
        "confidence": 0.95,
    })

    return handler


@pytest.fixture
def mock_rat_generator():
    """Create a mock RAT generator."""
    generator = MagicMock()

    generator.create_registry = MagicMock(return_value={
        "registry_id": "RAT-test-123",
        "status": "draft",
        "activities_count": 5,
        "total_subjects_affected": 8,
    })

    generator.get_registry = MagicMock(return_value={
        "registry_id": "RAT-test-123",
        "company_name": "Empresa Test S.A.",
        "status": "draft",
        "activities": [
            {
                "name": "Gestión de Clientes",
                "purpose": "Mantener relación comercial",
                "data_categories": ["nombre", "email", "teléfono"],
                "legal_basis": "CONTRACT",
            },
        ],
    })

    generator.validate_registry = MagicMock(return_value={
        "is_valid": True,
        "completeness_score": 0.85,
        "missing_fields": [],
        "recommendations": ["Agregar categorías de datos sensibles"],
    })

    generator.generate_pdf = MagicMock(return_value=b"%PDF-1.4\nTest PDF content")

    generator.list_registries = MagicMock(return_value=[
        {"registry_id": "RAT-1", "status": "draft", "company_name": "Empresa 1"},
        {"registry_id": "RAT-2", "status": "submitted", "company_name": "Empresa 2"},
    ])

    return generator


@pytest.fixture
def mock_email_service():
    """Create a mock email service."""
    service = MagicMock()

    service.send_email = AsyncMock(return_value={
        "success": True,
        "message_id": "msg-123",
    })

    service.send_template_email = AsyncMock(return_value={
        "success": True,
        "message_id": "msg-456",
    })

    service.send_bulk_emails = AsyncMock(return_value={
        "sent": 95,
        "failed": 5,
        "results": [...],
    })

    service.validate_email = MagicMock(return_value={
        "is_valid": True,
        "domain": "empresa.com",
        "is_disposable": False,
    })

    return service


@pytest.fixture
def mock_ollama_client():
    """Create a mock Ollama client."""
    client = MagicMock()

    client.generate = AsyncMock(return_value={
        "response": "Esta es una respuesta generada por el modelo.",
        "model": "llama3.3",
        "total_duration": 1500000000,
    })

    client.chat = AsyncMock(return_value={
        "message": {
            "role": "assistant",
            "content": "Respuesta del chat con el modelo.",
        },
        "model": "llama3.3",
    })

    client.list_models = MagicMock(return_value=[
        {"name": "llama3.3", "size": 4500000000, "modified_at": datetime.utcnow()},
        {"name": "mistral", "size": 4200000000, "modified_at": datetime.utcnow()},
    ])

    client.pull_model = AsyncMock(return_value={
        "status": "success",
        "model": "llama3.3",
    })

    return client


@pytest.fixture
def mock_chromadb_client():
    """Create a mock ChromaDB client."""
    client = MagicMock()

    client.create_collection = MagicMock(return_value={
        "name": "normativa_lopdp",
        "id": "col-123",
    })

    client.get_collection = MagicMock(return_value={
        "name": "normativa_lopdp",
        "count": 150,
    })

    client.add = MagicMock(return_value={"ids": ["doc-1", "doc-2"]})

    client.query = MagicMock(return_value={
        "documents": ["Texto encontrado..."],
        "distances": [0.15],
        "metadatas": [{"source": "LOPDP Art. 15"}],
    })

    client.delete_collection = MagicMock(return_value={"status": "success"})

    return client


@pytest.fixture
def mock_notification_service():
    """Create a mock notification service."""
    service = MagicMock()

    service.create_notification = MagicMock(return_value={
        "notification_id": "notif-123",
        "type": "deadline_reminder",
        "status": "pending",
    })

    service.get_user_notifications = MagicMock(return_value=[
        {
            "notification_id": "notif-1",
            "type": "deadline_reminder",
            "title": "Recordatorio DPD",
            "message": "Su certificado DPD vence pronto",
            "is_read": False,
            "created_at": datetime.utcnow().isoformat(),
        },
    ])

    service.mark_as_read = MagicMock(return_value={"success": True})

    service.mark_all_as_read = MagicMock(return_value={"success": True, "count": 5})

    service.get_user_preferences = MagicMock(return_value={
        "email_notifications": True,
        "deadline_reminders": True,
        "weekly_digest": False,
    })

    service.update_preferences = MagicMock(return_value={"success": True})

    return service
