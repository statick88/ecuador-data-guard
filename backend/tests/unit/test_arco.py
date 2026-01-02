"""
Unit Tests for ARCO-PAL Module.

Tests ARCO request handling, deadline tracking, and response generation.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from datetime import datetime, timedelta


class TestARCOHandler:
    """Test cases for ARCOHandler class."""
    
    @pytest.fixture
    def handler(self):
        """Create an ARCOHandler instance for testing."""
        from modules.arco_pal import ARCOHandler
        return ARCOHandler(company_id="test-company")
    
    @pytest.mark.asyncio
    async def test_create_request(self, handler):
        """Test ARCO request creation."""
        titular_info = {
            "full_name": "Carlos López",
            "email": "carlos@example.com",
            "document_type": "cedula",
            "document_number": "1712345678",
        }
        
        result = await handler.create_request(
            titular_info=titular_info,
            rights_requested=["access", "rectification"],
            priority="standard",
        )
        
        assert result is not None
        assert result.request_id.startswith("ARCO-")
        assert result.status.value == "pending"
        assert len(result.rights_requested) == 2
    
    @pytest.mark.asyncio
    async def test_create_request_with_deadline(self, handler):
        """Test that deadline is correctly set for standard request."""
        titular_info = {
            "full_name": "Carlos López",
            "email": "carlos@example.com",
            "document_type": "cedula",
            "document_number": "1712345678",
        }
        
        result = await handler.create_request(
            titular_info=titular_info,
            rights_requested=["access"],
            priority="standard",
        )
        
        # Standard request should have 15-day deadline
        expected_deadline = datetime.utcnow() + timedelta(days=15)
        deadline_diff = abs((result.response_deadline - expected_deadline).total_seconds())
        
        assert deadline_diff < 5  # Allow 5 second tolerance
    
    @pytest.mark.asyncio
    async def test_create_request_urgent_deadline(self, handler):
        """Test that urgent request has shorter deadline."""
        titular_info = {
            "full_name": "Carlos López",
            "email": "carlos@example.com",
            "document_type": "cedula",
            "document_number": "1712345678",
        }
        
        result = await handler.create_request(
            titular_info=titular_info,
            rights_requested=["access"],
            priority="urgent",
        )
        
        # Urgent request should have 7-day deadline
        expected_deadline = datetime.utcnow() + timedelta(days=7)
        deadline_diff = abs((result.response_deadline - expected_deadline).total_seconds())
        
        assert deadline_diff < 5
    
    @pytest.mark.asyncio
    async def test_verify_identity(self, handler):
        """Test identity verification."""
        # Create a request first
        titular_info = {
            "full_name": "Carlos López",
            "email": "carlos@example.com",
            "document_type": "cedula",
            "document_number": "1712345678",
        }
        
        request = await handler.create_request(
            titular_info=titular_info,
            rights_requested=["access"],
        )
        
        # Verify identity
        verification_data = {
            "document_type": "cedula",
            "document_number": "1712345678",
            "document_front_image": "/uploads/front.jpg",
            "selfi_image": "/uploads/selfie.jpg",
        }
        
        result = await handler.verify_identity(
            request_id=request.request_id,
            verification_data=verification_data,
        )
        
        assert result is True
        
        # Check that verification was stored
        updated_request = handler._requests[request.request_id]
        assert updated_request.document_verification is not None
        assert updated_request.titular.verified is True
    
    @pytest.mark.asyncio
    async def test_check_deadline_compliance_within_deadline(self, handler):
        """Test deadline compliance check when within deadline."""
        # Create a request
        titular_info = {
            "full_name": "Carlos López",
            "email": "carlos@example.com",
            "document_type": "cedula",
            "document_number": "1712345678",
        }
        
        request = await handler.create_request(
            titular_info=titular_info,
            rights_requested=["access"],
        )
        
        compliance = handler.check_deadline_compliance(request.request_id)
        
        assert compliance["is_overdue"] is False
        assert compliance["days_remaining"] > 0
        assert compliance["compliance_status"] == "COMPLIANT"
    
    @pytest.mark.asyncio
    async def test_get_pending_requests(self, handler):
        """Test getting pending requests."""
        # Create multiple requests
        for i in range(3):
            titular_info = {
                "full_name": f"Titular {i}",
                "email": f"titular{i}@example.com",
                "document_type": "cedula",
                "document_number": f"171234567{i}",
            }
            await handler.create_request(
                titular_info=titular_info,
                rights_requested=["access"],
            )
        
        pending = handler.get_pending_requests()
        
        assert len(pending) == 3
    
    @pytest.mark.asyncio
    async def test_get_overdue_requests(self, handler):
        """Test getting overdue requests."""
        # Create a request
        titular_info = {
            "full_name": "Carlos López",
            "email": "carlos@example.com",
            "document_type": "cedula",
            "document_number": "1712345678",
        }
        
        request = await handler.create_request(
            titular_info=titular_info,
            rights_requested=["access"],
        )
        
        # Manually set deadline to past
        handler._requests[request.request_id].response_deadline = datetime.utcnow() - timedelta(days=1)
        
        overdue = handler.get_overdue_requests()
        
        assert len(overdue) == 1
        assert overdue[0].request_id == request.request_id


class TestARCORights:
    """Test ARCO rights enumeration."""
    
    def test_all_rights_defined(self):
        """Test that all ARCO rights are defined."""
        from modules.arco_pal import ARCORight
        
        expected_rights = [
            "access",
            "rectification",
            "cancellation",
            "opposition",
            "portability",
            "deletion",
        ]
        
        for right in expected_rights:
            assert hasattr(ARCORight, right.upper())
    
    def test_right_values(self):
        """Test ARCO right values."""
        from modules.arco_pal import ARCORight
        
        assert ARCORight.ACCESS.value == "access"
        assert ARCORight.RECTIFICATION.value == "rectification"
        assert ARCORight.CANCELLATION.value == "cancellation"
        assert ARCORight.OPPOSITION.value == "opposition"
        assert ARCORight.PORTABILITY.value == "portability"
        assert ARCORight.DELETION.value == "deletion"


class TestARCODeadlineTracking:
    """Test ARCO deadline tracking functionality."""
    
    def test_15_day_deadline_requirement(self, handler):
        """Test that 15-day deadline is enforced."""
        # LOPDP Article 44 requires 15-day response
        
        titular_info = {
            "full_name": "Test User",
            "email": "test@example.com",
            "document_type": "cedula",
            "document_number": "1712345678",
        }
        
        result = await handler.create_request(
            titular_info=titular_info,
            rights_requested=["access"],
            priority="standard",
        )
        
        days_until_deadline = (result.response_deadline - datetime.utcnow()).days
        
        # Should be approximately 15 days
        assert 14 <= days_until_deadline <= 15
    
    def test_deadline_extension_for_additional_info(self, handler):
        """Test that requesting additional info extends deadline."""
        titular_info = {
            "full_name": "Test User",
            "email": "test@example.com",
            "document_type": "cedula",
            "document_number": "1712345678",
        }
        
        request = await handler.create_request(
            titular_info=titular_info,
            rights_requested=["access"],
        )
        
        original_deadline = request.response_deadline
        
        # Request additional info
        await handler.request_additional_info(
            request_id=request.request_id,
            info_required=["Documento de identidad"],
        )
        
        # Deadline should be extended
        updated_request = handler._requests[request.request_id]
        assert updated_request.response_deadline > original_deadline


class TestARCOResponseGeneration:
    """Test ARCO response generation."""
    
    @pytest.mark.asyncio
    async def test_generate_response_approved(self, handler):
        """Test generating approved response."""
        titular_info = {
            "full_name": "Test User",
            "email": "test@example.com",
            "document_type": "cedula",
            "document_number": "1712345678",
        }
        
        request = await handler.create_request(
            titular_info=titular_info,
            rights_requested=["access"],
        )
        
        with patch.object(handler, '_generate_response_content') as mock_generate:
            mock_generate.return_value = {
                "ai_generated": True,
                "content": "Su solicitud ha sido aprobada...",
            }
            
            result = await handler.generate_response(
                request_id=request.request_id,
                company_data={},
            )
            
            assert result.status.value == "APPROVED"
            assert result.is_compliant is True
    
    @pytest.mark.asyncio
    async def test_generate_response_outside_deadline(self, handler):
        """Test response generation outside deadline."""
        titular_info = {
            "full_name": "Test User",
            "email": "test@example.com",
            "document_type": "cedula",
            "document_number": "1712345678",
        }
        
        request = await handler.create_request(
            titular_info=titular_info,
            rights_requested=["access"],
        )
        
        # Manually set deadline to past
        handler._requests[request.request_id].response_deadline = datetime.utcnow() - timedelta(days=1)
        
        result = await handler.generate_response(
            request_id=request.request_id,
            company_data={},
        )
        
        assert result.within_deadline is False
        assert result.is_compliant is False
