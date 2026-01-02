"""
Integration Tests for API Endpoints.

Tests the complete API flow including authentication, authorization,
and business logic endpoints.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta
from httpx import AsyncClient, ASGITransport
from fastapi import status


# -----------------------------------------------------------------------------
# Test Configuration
# -----------------------------------------------------------------------------
pytestmark = pytest.mark.integration


# -----------------------------------------------------------------------------
# Helper Functions
# -----------------------------------------------------------------------------
def create_auth_headers(token: str) -> dict:
    """Create authorization headers with JWT token."""
    return {"Authorization": f"Bearer {token}"}


def create_content_headers() -> dict:
    """Create headers for JSON content."""
    return {"Content-Type": "application/json"}


# -----------------------------------------------------------------------------
# Authentication Endpoint Tests
# -----------------------------------------------------------------------------
class TestAuthEndpoints:
    """Test authentication and authorization endpoints."""

    @pytest.fixture
    def mock_auth_handler(self):
        """Create mock auth handler."""
        handler = MagicMock()
        handler.create_access_token.return_value = "test-access-token"
        handler.create_refresh_token.return_value = "test-refresh-token"
        handler.verify_password.return_value = True
        handler.hash_password.return_value = "hashed-password"
        handler.decode_token.return_value = {
            "sub": "user-test-123",
            "email": "test@empresa.com",
            "role": "EMPRESA_ADMIN",
            "company_id": "company-test-123",
        }
        return handler

    @pytest.mark.asyncio
    async def test_health_check(self, mock_app):
        """Test basic health check endpoint."""
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
        assert data["version"] == "1.0.0"

    @pytest.mark.asyncio
    async def test_root_endpoint(self, mock_app):
        """Test root API endpoint."""
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "documentation" in data

    @pytest.mark.asyncio
    async def test_login_success(self, mock_app, mock_auth_handler):
        """Test successful user login."""
        with patch("api.routers.auth.auth_handler", mock_auth_handler):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/auth/login",
                    json={
                        "email": "test@empresa.com",
                        "password": "securepassword123",
                    },
                )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_login_invalid_credentials(self, mock_app, mock_auth_handler):
        """Test login with invalid credentials."""
        mock_auth_handler.verify_password.return_value = False

        with patch("api.routers.auth.auth_handler", mock_auth_handler):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/auth/login",
                    json={
                        "email": "test@empresa.com",
                        "password": "wrongpassword",
                    },
                )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        data = response.json()
        assert data["success"] is False

    @pytest.mark.asyncio
    async def test_login_missing_fields(self, mock_app):
        """Test login with missing required fields."""
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/auth/login",
                json={"email": "test@empresa.com"},
            )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_register_success(self, mock_app, mock_auth_handler):
        """Test successful user registration."""
        with patch("api.routers.auth.auth_handler", mock_auth_handler):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/auth/register",
                    json={
                        "email": "newuser@empresa.com",
                        "password": "securepassword123",
                        "company_name": "Nueva Empresa S.A.",
                        "company_type": "PYME",
                        "employee_count": 25,
                        "data_subjects_count": 100,
                    },
                )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["success"] is True

    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, mock_app, mock_auth_handler):
        """Test registration with existing email."""
        mock_auth_handler.verify_password.side_effect = Exception("User already exists")

        with patch("api.routers.auth.auth_handler", mock_auth_handler):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/auth/register",
                    json={
                        "email": "existing@empresa.com",
                        "password": "securepassword123",
                        "company_name": "Empresa",
                        "company_type": "PYME",
                        "employee_count": 25,
                        "data_subjects_count": 100,
                    },
                )

        assert response.status_code == status.HTTP_400_BAD_REQUEST


# -----------------------------------------------------------------------------
# Gap Analysis Endpoint Tests
# -----------------------------------------------------------------------------
class TestGapAnalysisEndpoints:
    """Test gap analysis and compliance endpoints."""

    @pytest.fixture
    def valid_token(self, mock_user):
        """Create a valid JWT token."""
        from jose import jwt
        from api.config.settings import settings
        from datetime import datetime

        payload = {
            "sub": mock_user["id"],
            "email": mock_user["email"],
            "role": mock_user["role"],
            "company_id": mock_user["company_id"],
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow(),
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    @pytest.mark.asyncio
    async def test_create_gap_analysis_unauthorized(self, mock_app):
        """Test creating gap analysis without authentication."""
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/gap-analyses",
                json={"company_id": "company-test-123"},
            )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_create_gap_analysis_success(
        self, mock_app, mock_gap_assessor, valid_token
    ):
        """Test successful gap analysis creation."""
        with patch("api.routers.gap_analysis.gap_assessor", mock_gap_assessor):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/gap-analyses",
                    headers={**create_auth_headers(valid_token)},
                    json={
                        "company_id": "company-test-123",
                        "obligations_checklist": {
                            "DPD_REGISTRADO": True,
                            "RAT_COMPLETO": False,
                            "ARCO_15_DIAS": True,
                        },
                    },
                )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["success"] is True
        assert "analysis_id" in data

    @pytest.mark.asyncio
    async def test_get_gap_analysis_by_id(self, mock_app, mock_gap_assessor, valid_token):
        """Test retrieving gap analysis by ID."""
        mock_gap_assessor.get_analysis.return_value = {
            "analysis_id": "GA-test-123",
            "overall_score": 0.72,
            "overall_level": "good",
        }

        with patch("api.routers.gap_analysis.gap_assessor", mock_gap_assessor):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get(
                    "/api/gap-analyses/GA-test-123",
                    headers=create_auth_headers(valid_token),
                )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["analysis_id"] == "GA-test-123"

    @pytest.mark.asyncio
    async def test_list_gap_analyses(self, mock_app, mock_gap_assessor, valid_token):
        """Test listing gap analyses for a company."""
        mock_gap_assessor.list_analyses.return_value = [
            {"analysis_id": "GA-1", "overall_score": 0.65},
            {"analysis_id": "GA-2", "overall_score": 0.72},
        ]

        with patch("api.routers.gap_analysis.gap_assessor", mock_gap_assessor):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get(
                    "/api/gap-analyses",
                    headers=create_auth_headers(valid_token),
                    params={"company_id": "company-test-123"},
                )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "analyses" in data
        assert len(data["analyses"]) == 2

    @pytest.mark.asyncio
    async def test_get_risk_matrix(self, mock_app, mock_risk_matrix, valid_token):
        """Test retrieving risk matrix."""
        mock_risk_matrix.generate_matrix.return_value = {
            "risk_score": 45,
            "risk_level": "MEDIO",
            "risk_factors": [
                {"factor": " Volumetría", "score": 30, "level": "BAJO"},
                {"factor": "Sensibilidad", "score": 60, "level": "MEDIO"},
            ],
        }

        with patch("api.routers.gap_analysis.risk_matrix", mock_risk_matrix):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get(
                    "/api/gap-analyses/risk-matrix",
                    headers=create_auth_headers(valid_token),
                    params={"company_id": "company-test-123"},
                )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "risk_score" in data
        assert "risk_level" in data

    @pytest.mark.asyncio
    async def test_calculate_penalties(self, mock_app, mock_multas_calculator, valid_token):
        """Test penalty calculation."""
        mock_multas_calculator.calculate_penalty.return_value = {
            "estimated_penalty": 15000.0,
            "max_penalty": 50000.0,
            "calculation_factors": {
                "volume_negocio": 1500000.0,
                "percentage": 0.01,
                "severity_multiplier": 1.0,
            },
        }

        with patch("api.routers.gap_analysis.multas_calculator", mock_multas_calculator):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/gap-analyses/calculate-penalties",
                    headers=create_auth_headers(valid_token),
                    json={
                        "company_id": "company-test-123",
                        "annual_revenue": 1500000.0,
                        "non_compliant_count": 3,
                    },
                )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "estimated_penalty" in data


# -----------------------------------------------------------------------------
# ARCO-PAL Endpoint Tests
# -----------------------------------------------------------------------------
class TestARCOEndpoints:
    """Test ARCO-PAL request management endpoints."""

    @pytest.fixture
    def valid_token(self, mock_user):
        """Create a valid JWT token."""
        from jose import jwt
        from api.config.settings import settings
        from datetime import datetime

        payload = {
            "sub": mock_user["id"],
            "email": mock_user["email"],
            "role": mock_user["role"],
            "company_id": mock_user["company_id"],
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow(),
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    @pytest.mark.asyncio
    async def test_create_arco_request(self, mock_app, mock_arco_handler, valid_token):
        """Test creating ARCO request."""
        mock_arco_handler.create_request.return_value = {
            "request_id": "ARCO-test-123",
            "status": "pending",
            "submission_date": datetime.utcnow().isoformat(),
            "response_deadline": (datetime.utcnow() + timedelta(days=15)).isoformat(),
        }

        with patch("api.routers.arco.arco_handler", mock_arco_handler):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/arco/requests",
                    headers=create_auth_headers(valid_token),
                    json={
                        "right": "access",
                        "titular_name": "Carlos López",
                        "titular_email": "carlos@example.com",
                        "titular_document_type": "CEDULA",
                        "titular_document_number": "1234567890",
                    },
                )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["success"] is True
        assert data["request_id"] == "ARCO-test-123"

    @pytest.mark.asyncio
    async def test_list_arco_requests(self, mock_app, mock_arco_handler, valid_token):
        """Test listing ARCO requests."""
        mock_arco_handler.list_requests.return_value = [
            {"request_id": "ARCO-1", "status": "pending", "right": "access"},
            {"request_id": "ARCO-2", "status": "completed", "right": "rectification"},
        ]

        with patch("api.routers.arco.arco_handler", mock_arco_handler):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get(
                    "/api/arco/requests",
                    headers=create_auth_headers(valid_token),
                    params={"status": "pending"},
                )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "requests" in data

    @pytest.mark.asyncio
    async def test_process_arco_request(self, mock_app, mock_arco_handler, valid_token):
        """Test processing ARCO request response."""
        mock_arco_handler.process_response.return_value = {
            "request_id": "ARCO-test-123",
            "status": "completed",
            "response_data": {...},
        }

        with patch("api.routers.arco.arco_handler", mock_arco_handler):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/arco/requests/ARCO-test-123/process",
                    headers=create_auth_headers(valid_token),
                    json={
                        "response_action": "approve",
                        "response_data": {
                            "access_data": {
                                "data_categories": ["nombre", "email", "teléfono"],
                                "data_details": "Información de cliente",
                            }
                        },
                    },
                )

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_check_15_day_deadline(self, mock_app, mock_arco_handler, valid_token):
        """Test 15-day deadline check."""
        mock_arco_handler.check_deadline.return_value = {
            "request_id": "ARCO-test-123",
            "days_remaining": 7,
            "is_overdue": False,
            "urgency_level": "MEDIUM",
        }

        with patch("api.routers.arco.arco_handler", mock_arco_handler):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get(
                    "/api/arco/requests/ARCO-test-123/deadline",
                    headers=create_auth_headers(valid_token),
                )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "days_remaining" in data


# -----------------------------------------------------------------------------
# RAT Registry Endpoint Tests
# -----------------------------------------------------------------------------
class TestRATEndpoints:
    """Test RAT registry management endpoints."""

    @pytest.fixture
    def valid_token(self, mock_user):
        """Create a valid JWT token."""
        from jose import jwt
        from api.config.settings import settings
        from datetime import datetime

        payload = {
            "sub": mock_user["id"],
            "email": mock_user["email"],
            "role": mock_user["role"],
            "company_id": mock_user["company_id"],
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow(),
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    @pytest.mark.asyncio
    async def test_create_rat_registry(self, mock_app, mock_rat_generator, valid_token):
        """Test creating RAT registry."""
        mock_rat_generator.create_registry.return_value = {
            "registry_id": "RAT-test-123",
            "status": "draft",
            "activities_count": 5,
        }

        with patch("api.routers.rat.rat_generator", mock_rat_generator):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/rat/registries",
                    headers=create_auth_headers(valid_token),
                    json={
                        "company_id": "company-test-123",
                        "activities": [
                            {
                                "name": "Gestión de Clientes",
                                "purpose": "Mantener relación comercial",
                                "data_categories": ["nombre", "email", "teléfono"],
                                "legal_basis": "CONTRACT",
                            }
                        ],
                    },
                )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["success"] is True
        assert data["registry_id"] == "RAT-test-123"

    @pytest.mark.asyncio
    async def test_validate_rat_completeness(
        self, mock_app, mock_rat_generator, valid_token
    ):
        """Test RAT validation."""
        mock_rat_generator.validate_registry.return_value = {
            "is_valid": True,
            "completeness_score": 0.85,
            "missing_fields": [],
            "recommendations": ["Agregar categorías de datos sensibles"],
        }

        with patch("api.routers.rat.rat_generator", mock_rat_generator):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.post(
                    "/api/rat/registries/RAT-test-123/validate",
                    headers=create_auth_headers(valid_token),
                )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["is_valid"] is True

    @pytest.mark.asyncio
    async def test_get_rat_pdf(self, mock_app, mock_rat_generator, valid_token):
        """Test downloading RAT as PDF."""
        mock_rat_generator.generate_pdf.return_value = b"%PDF-1.4..."

        with patch("api.routers.rat.rat_generator", mock_rat_generator):
            transport = ASGITransport(app=mock_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get(
                    "/api/rat/registries/RAT-test-123/pdf",
                    headers=create_auth_headers(valid_token),
                )

        assert response.status_code == status.HTTP_200_OK
        assert response.headers["content-type"] == "application/pdf"


# -----------------------------------------------------------------------------
# Notifications Endpoint Tests
# -----------------------------------------------------------------------------
class TestNotificationEndpoints:
    """Test notification management endpoints."""

    @pytest.fixture
    def valid_token(self, mock_user):
        """Create a valid JWT token."""
        from jose import jwt
        from api.config.settings import settings
        from datetime import datetime

        payload = {
            "sub": mock_user["id"],
            "email": mock_user["email"],
            "role": mock_user["role"],
            "company_id": mock_user["company_id"],
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow(),
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    @pytest.mark.asyncio
    async def test_list_notifications(self, mock_app, valid_token):
        """Test listing user notifications."""
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/notifications",
                headers=create_auth_headers(valid_token),
            )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "notifications" in data

    @pytest.mark.asyncio
    async def test_mark_notification_read(self, mock_app, valid_token):
        """Test marking notification as read."""
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.put(
                "/api/notifications/notif-123/read",
                headers=create_auth_headers(valid_token),
            )

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_mark_all_read(self, mock_app, valid_token):
        """Test marking all notifications as read."""
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.put(
                "/api/notifications/read-all",
                headers=create_auth_headers(valid_token),
            )

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_get_notification_preferences(self, mock_app, valid_token):
        """Test getting notification preferences."""
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/notifications/preferences",
                headers=create_auth_headers(valid_token),
            )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "email_notifications" in data
        assert "deadline_reminders" in data


# -----------------------------------------------------------------------------
# Admin Endpoint Tests
# -----------------------------------------------------------------------------
class TestAdminEndpoints:
    """Test administration endpoints."""

    @pytest.fixture
    def admin_token(self):
        """Create admin JWT token."""
        from jose import jwt
        from api.config.settings import settings
        from datetime import datetime

        payload = {
            "sub": "admin-user-123",
            "email": "admin@ecuatordataguard.ec",
            "role": "ADMIN",
            "company_id": "system",
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow(),
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    @pytest.mark.asyncio
    async def test_list_users_unauthorized(self, mock_app, mock_user):
        """Test listing users without admin role."""
        from jose import jwt
        from api.config.settings import settings
        from datetime import datetime

        # Create non-admin token
        payload = {
            "sub": mock_user["id"],
            "email": mock_user["email"],
            "role": "EMPRESA_USER",  # Not admin
            "company_id": mock_user["company_id"],
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow(),
        }
        non_admin_token = jwt.encode(
            payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM
        )

        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/admin/users",
                headers=create_auth_headers(non_admin_token),
            )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.asyncio
    async def test_list_users_admin(self, mock_app, admin_token):
        """Test listing users with admin role."""
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/admin/users",
                headers=create_auth_headers(admin_token),
            )

        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_get_system_statistics(self, mock_app, admin_token):
        """Test getting system statistics."""
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/admin/statistics",
                headers=create_auth_headers(admin_token),
            )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "total_companies" in data
        assert "total_users" in data
        assert "total_analyses" in data


# -----------------------------------------------------------------------------
# Rate Limiting Tests
# -----------------------------------------------------------------------------
class TestRateLimiting:
    """Test rate limiting functionality."""

    @pytest.mark.asyncio
    async def test_rate_limit_exceeded(self, mock_app, valid_jwt_token):
        """Test rate limit enforcement."""
        # Simulate multiple requests to exceed rate limit
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            responses = []
            for _ in range(100):  # Exceed typical rate limit
                response = await client.get(
                    "/api/gap-analyses",
                    headers=create_auth_headers(valid_jwt_token),
                )
                responses.append(response.status_code)

        # At least some requests should be rate limited
        assert status.HTTP_429_TOO_MANY_REQUESTS in responses


# -----------------------------------------------------------------------------
# Input Validation Tests
# -----------------------------------------------------------------------------
class TestInputValidation:
    """Test input validation and sanitization."""

    @pytest.mark.asyncio
    async def test_sql_injection_prevention(self, mock_app, valid_token):
        """Test SQL injection attempts are blocked."""
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/auth/login",
                headers=create_content_headers(),
                json={
                    "email": "' OR '1'='1",
                    "password": "anything",
                },
            )

        # Should not return success
        assert response.status_code != status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_xss_prevention(self, mock_app, valid_token):
        """Test XSS attempts in input fields."""
        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/gap-analyses",
                headers=create_auth_headers(valid_token),
                json={
                    "company_id": "company-test-123",
                    "obligations_checklist": {
                        "<script>alert('xss')</script>": True,
                    },
                },
            )

        # Should be sanitized or rejected
        assert response.status_code in [
            status.HTTP_400_BAD_REQUEST,
            status.HTTP_422_UNPROCESSABLE_ENTITY,
        ]

    @pytest.mark.asyncio
    async def test_max_request_size(self, mock_app, valid_token):
        """Test maximum request size enforcement."""
        large_data = "x" * 10 * 1024 * 1024  # 10MB

        transport = ASGITransport(app=mock_app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/gap-analyses",
                headers=create_auth_headers(valid_token),
                json={
                    "company_id": "company-test-123",
                    "large_field": large_data,
                },
            )

        # Should be rejected due to size
        assert response.status_code in [
            status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            status.HTTP_422_UNPROCESSABLE_ENTITY,
        ]
