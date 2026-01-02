"""
Pytest Configuration and Fixtures for Ecuador Data Guard Tests.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

import asyncio
import pytest
import pytest_asyncio
from unittest.mock import MagicMock, AsyncMock, patch
from datetime import datetime, timedelta
from typing import Generator


# -----------------------------------------------------------------------------
# Async Event Loop Fixture
# -----------------------------------------------------------------------------
@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# -----------------------------------------------------------------------------
# Mock Data Fixtures
# -----------------------------------------------------------------------------
@pytest.fixture
def mock_company_data() -> dict:
    """Sample company data for testing."""
    return {
        "company_name": "Empresa Test S.A.",
        "company_type": "PYME",
        "employee_count": 50,
        "data_subjects_count": 500,
        "annual_revenue": 1000000.0,
        "processing_activities": ["clientes", "empleados"],
        "policies": ["politica_privacidad", "politica_seguridad"],
        "processes": ["proceso_onboarding", "proceso_ventas"],
        "documentation": {
            "dpd_certificate": True,
            "rat_document": True,
            "security_policy": True,
        },
        "general_compliance_score": 0.65,
    }


@pytest.fixture
def mock_user() -> dict:
    """Sample user data for testing."""
    return {
        "id": "user-test-123",
        "email": "test@empresa.com",
        "role": "EMPRESA_ADMIN",
        "company_id": "company-test-123",
    }


@pytest.fixture
def mock_company() -> dict:
    """Sample company for testing."""
    return {
        "id": "company-test-123",
        "name": "Empresa Test S.A.",
        "ruc": "1234567890001",
        "legal_representative": "Juan Pérez",
        "dpd_name": "María García",
        "is_active": True,
    }


@pytest.fixture
def mock_gap_analysis_result() -> dict:
    """Sample gap analysis result for testing."""
    return {
        "analysis_id": "GA-test-123",
        "overall_score": 0.72,
        "overall_level": "good",
        "total_obligations": 15,
        "compliant_count": 8,
        "partial_count": 4,
        "non_compliant_count": 3,
        "estimated_penalty_risk": 15000.0,
        "estimated_penalty_max": 50000.0,
        "compliance_trajectory": "MEJORANDO",
        "critical_findings": [
            "CRÍTICO: DPD no registrado",
            "ALTO: RAT incompleto",
        ],
        "priority_actions": [
            "[1] Registrar DPD antes del 31/12/2025",
            "[3] Completar RAT",
        ],
        "recommendations": [
            "Priorizar obligaciones críticas",
            "Designar DPD interno o externo",
        ],
    }


@pytest.fixture
def mock_arco_request() -> dict:
    """Sample ARCO request for testing."""
    return {
        "request_id": "ARCO-test-123",
        "status": "pending",
        "rights_requested": ["access", "rectification"],
        "submission_date": datetime.utcnow().isoformat(),
        "response_deadline": (datetime.utcnow() + timedelta(days=15)).isoformat(),
        "titular": {
            "name": "Carlos López",
            "email": "carlos@example.com",
            "document_type": "CEDULA",
        },
    }


@pytest.fixture
def mock_rat_registry() -> dict:
    """Sample RAT registry for testing."""
    return {
        "registry_id": "RAT-test-123",
        "company_name": "Empresa Test S.A.",
        "ruc": "1234567890001",
        "activities_count": 5,
        "total_subjects_affected": 8,
        "total_data_categories": 5,
        "has_international_transfers": True,
        "sensitive_data_processing": True,
        "status": "draft",
    }


# -----------------------------------------------------------------------------
# Mock Objects Fixtures
# -----------------------------------------------------------------------------
@pytest.fixture
def mock_auth_handler():
    """Create a mock auth handler."""
    handler = MagicMock()
    handler.create_access_token.return_value = "test-access-token"
    handler.create_refresh_token.return_value = "test-refresh-token"
    handler.verify_password.return_value = True
    handler.hash_password.return_value = "hashed-password"
    handler.decode_token.return_value = {"sub": "user-test-123", "role": "EMPRESA_ADMIN"}
    return handler


@pytest.fixture
def mock_model_selector():
    """Create a mock model selector."""
    selector = MagicMock()
    selector.select_model.return_value = MagicMock(value="llama3.3")
    selector.generate.return_value = AsyncMock(return_value="Generated response")
    return selector


@pytest.fixture
def mock_prompt_shield():
    """Create a mock prompt shield."""
    shield = MagicMock()
    shield.sanitize.return_value = MagicMock(
        sanitized_text="Test text",
        detected_entities=[],
        redactions_count=0,
        risk_level="low",
        was_modified=False,
        warnings=[],
    )
    return shield


# -----------------------------------------------------------------------------
# API Client Fixtures
# -----------------------------------------------------------------------------
@pytest.fixture
def mock_api_client():
    """Create a mock API client."""
    client = MagicMock()
    client.get.return_value = MagicMock(
        status_code=200,
        json.return_value={"success": True},
    )
    client.post.return_value = MagicMock(
        status_code=200,
        json.return_value={"success": True, "access_token": "token"},
    )
    return client


# -----------------------------------------------------------------------------
# Database Fixtures
# -----------------------------------------------------------------------------
@pytest_asyncio.fixture
async def test_db_session():
    """Create a test database session."""
    # In production, this would connect to a test database
    # For now, return a mock session
    session = AsyncMock()
    session.execute.return_value = MagicMock(scalars=MagicMock(all=MagicMock(return_value=[])))
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.close = AsyncMock()
    yield session


# -----------------------------------------------------------------------------
# Handler Fixtures (from fixtures/handlers.py)
# -----------------------------------------------------------------------------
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
        {"analysis_id": "GA-1", "overall_score": 0.65},
        {"analysis_id": "GA-2", "overall_score": 0.72},
    ])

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
        ],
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
        },
    })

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
    })

    handler.list_requests = MagicMock(return_value=[
        {"request_id": "ARCO-1", "status": "pending"},
        {"request_id": "ARCO-2", "status": "completed"},
    ])

    handler.process_response = AsyncMock(return_value={
        "request_id": "ARCO-test-123",
        "status": "completed",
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
    })

    generator.validate_registry = MagicMock(return_value={
        "is_valid": True,
        "completeness_score": 0.85,
    })

    generator.generate_pdf = MagicMock(return_value=b"%PDF-1.4")

    return generator


# -----------------------------------------------------------------------------
# JWT Token Fixtures
# -----------------------------------------------------------------------------
@pytest.fixture
def valid_jwt_token(mock_user) -> str:
    """Create a valid JWT token for testing."""
    from jose import jwt
    from ..config.settings import settings
    
    payload = {
        "sub": mock_user["id"],
        "email": mock_user["email"],
        "role": mock_user["role"],
        "company_id": mock_user["company_id"],
        "exp": datetime.utcnow() + timedelta(hours=1),
        "iat": datetime.utcnow(),
    }
    
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


@pytest.fixture
def expired_jwt_token(mock_user) -> str:
    """Create an expired JWT token for testing."""
    from jose import jwt
    from ..config.settings import settings
    
    payload = {
        "sub": mock_user["id"],
        "email": mock_user["email"],
        "role": mock_user["role"],
        "company_id": mock_user["company_id"],
        "exp": datetime.utcnow() - timedelta(hours=1),  # Expired
        "iat": datetime.utcnow() - timedelta(hours=2),
    }
    
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


# -----------------------------------------------------------------------------
# Response Helper Fixtures
# -----------------------------------------------------------------------------
@pytest.fixture
def api_success_response():
    """Standard API success response template."""
    return {
        "success": True,
        "message": "Operation completed successfully",
    }


@pytest.fixture
def api_error_response():
    """Standard API error response template."""
    return {
        "success": False,
        "error": "An error occurred",
        "message": "Operation failed",
    }


# -----------------------------------------------------------------------------
# Test Configuration Fixtures
# -----------------------------------------------------------------------------
@pytest.fixture
def test_settings():
    """Test settings override."""
    from ..config.settings import Settings
    
    return Settings(
        ENVIRONMENT="testing",
        DEBUG=True,
        SECRET_KEY="test-secret-key-for-testing-only",
        ACCESS_TOKEN_EXPIRE_MINUTES=60,
        REFRESH_TOKEN_EXPIRE_DAYS=7,
        ALGORITHM="HS256",
        DATABASE_URL="postgresql+asyncpg://test:test@localhost/test_db",
        REDIS_URL="redis://localhost:6379/0",
        OLLAMA_HOST="http://localhost:11434",
        CHROMA_HOST="http://localhost:8000",
    )


# -----------------------------------------------------------------------------
# File Upload Fixtures
# -----------------------------------------------------------------------------
@pytest.fixture
def sample_pdf_file():
    """Create a sample PDF file for upload testing."""
    import io
    from fastapi import UploadFile
    
    content = b"%PDF-1.4\ntest content"
    file = io.BytesIO(content)
    
    return UploadFile(
        filename="test_certificate.pdf",
        file=file,
        headers={"content-type": "application/pdf"},
    )


@pytest.fixture
def sample_image_file():
    """Create a sample image file for upload testing."""
    import io
    from fastapi import UploadFile
    
    # Simple 1x1 PNG
    content = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    file = io.BytesIO(content)
    
    return UploadFile(
        filename="test_document.png",
        file=file,
        headers={"content-type": "image/png"},
    )


# -----------------------------------------------------------------------------
# Async Test Helpers
# -----------------------------------------------------------------------------
def async_return(value):
    """Helper to return a value from an async function."""
    f = asyncio.Future()
    f.set_result(value)
    return f


def async_raise(exception):
    """Helper to raise an exception from an async function."""
    f = asyncio.Future()
    f.set_exception(exception)
    return f
