"""
Unit Tests for Auth Handler.

Tests JWT token creation, validation, and password hashing.

Author: Ecuador Data Guard Team
Version: 1.0.0
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch
from jose import jwt, ExpiredSignatureError


class TestAuthHandler:
    """Test cases for AuthHandler class."""
    
    def test_hash_password(self, auth_handler):
        """Test password hashing."""
        password = "secure-password-123"
        hashed = auth_handler.hash_password(password)
        
        # Hash should be different from original
        assert hashed != password
        # Hash should be a valid bcrypt hash
        assert hashed.startswith("$2b$")
    
    def test_verify_password_correct(self, auth_handler):
        """Test password verification with correct password."""
        password = "secure-password-123"
        hashed = auth_handler.hash_password(password)
        
        assert auth_handler.verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self, auth_handler):
        """Test password verification with incorrect password."""
        password = "secure-password-123"
        wrong_password = "wrong-password"
        hashed = auth_handler.hash_password(password)
        
        assert auth_handler.verify_password(wrong_password, hashed) is False
    
    def test_create_access_token(self, auth_handler, mock_user):
        """Test access token creation."""
        token = auth_handler.create_access_token(data={"sub": mock_user["id"]})
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_create_access_token_with_expiry(self, auth_handler, mock_user):
        """Test access token creation with custom expiry."""
        expires = timedelta(hours=2)
        token = auth_handler.create_access_token(
            data={"sub": mock_user["id"]},
            expires_delta=expires,
        )
        
        assert token is not None
        
        # Decode and verify expiry
        from config.settings import settings
        decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        assert "exp" in decoded
    
    def test_create_refresh_token(self, auth_handler, mock_user):
        """Test refresh token creation."""
        token = auth_handler.create_refresh_token(data={"sub": mock_user["id"]})
        
        assert token is not None
        assert isinstance(token, str)
    
    def test_create_tokens_pair(self, auth_handler, mock_user):
        """Test creation of access and refresh tokens pair."""
        tokens = auth_handler.create_tokens_pair(
            user_id=mock_user["id"],
            email=mock_user["email"],
            role=mock_user["role"],
        )
        
        assert "access_token" in tokens
        assert "refresh_token" in tokens
        assert "token_type" in tokens
        assert tokens["token_type"] == "bearer"
    
    def test_decode_valid_token(self, auth_handler, mock_user):
        """Test decoding a valid token."""
        token = auth_handler.create_access_token(data={"sub": mock_user["id"]})
        payload = auth_handler.decode_token(token)
        
        assert payload is not None
        assert payload["sub"] == mock_user["id"]
    
    def test_decode_invalid_token(self, auth_handler):
        """Test decoding an invalid token."""
        invalid_token = "invalid.token.here"
        
        with pytest.raises(jwt.JWTError):
            auth_handler.decode_token(invalid_token)
    
    def test_create_blacklisted_token(self, auth_handler, mock_user):
        """Test token blacklisting."""
        token = auth_handler.create_access_token(data={"sub": mock_user["id"]})
        blacklisted = auth_handler.create_blacklisted_token(token)
        
        # Blacklisted token should be marked
        assert "blacklisted" in blacklisted.lower() or "revoked" in blacklisted.lower()
    
    def test_validate_password_strength_valid(self, auth_handler):
        """Test password strength validation with valid password."""
        valid_passwords = [
            "SecurePass123!",
            "MyP@ssw0rd",
            "C0mpl3x!@#Password",
        ]
        
        for password in valid_passwords:
            result = auth_handler.validate_password_strength(password)
            assert result is True, f"Password {password} should be valid"
    
    def test_validate_password_strength_invalid(self, auth_handler):
        """Test password strength validation with invalid password."""
        invalid_passwords = [
            "short",
            "nouppercase123!",
            "NOLOWERCASE123!",
            "NoNumbers!!!",
            "no special chars 123",
        ]
        
        for password in invalid_passwords:
            result = auth_handler.validate_password_strength(password)
            assert result is False, f"Password {password} should be invalid"


class TestJWTTokenClaims:
    """Test JWT token claims and payload structure."""
    
    def test_access_token_contains_required_claims(
        self, auth_handler, mock_user, test_settings
    ):
        """Test that access token contains required claims."""
        token = auth_handler.create_access_token(
            data={
                "sub": mock_user["id"],
                "email": mock_user["email"],
                "role": mock_user["role"],
            }
        )
        
        decoded = jwt.decode(
            token,
            test_settings.SECRET_KEY,
            algorithms=[test_settings.ALGORITHM],
        )
        
        assert decoded["sub"] == mock_user["id"]
        assert decoded["email"] == mock_user["email"]
        assert decoded["role"] == mock_user["role"]
        assert "exp" in decoded
        assert "iat" in decoded
    
    def test_refresh_token_contains_required_claims(
        self, auth_handler, mock_user, test_settings
    ):
        """Test that refresh token contains required claims."""
        token = auth_handler.create_refresh_token(
            data={"sub": mock_user["id"]}
        )
        
        decoded = jwt.decode(
            token,
            test_settings.SECRET_KEY,
            algorithms=[test_settings.ALGORITHM],
        )
        
        assert decoded["sub"] == mock_user["id"]
        assert decoded["type"] == "refresh"
        assert "exp" in decoded
        assert "iat" in decoded
    
    def test_token_expiry_time(self, auth_handler, mock_user, test_settings):
        """Test that token expiry is correctly set."""
        token = auth_handler.create_access_token(
            data={"sub": mock_user["id"]}
        )
        
        decoded = jwt.decode(
            token,
            test_settings.SECRET_KEY,
            algorithms=[test_settings.ALGORITHM],
        )
        
        exp_time = datetime.fromtimestamp(decoded["exp"])
        iat_time = datetime.fromtimestamp(decoded["iat"])
        
        # Expiry should be approximately 60 minutes from issued time
        expected_delta = timedelta(minutes=60)
        actual_delta = exp_time - iat_time
        
        assert abs((actual_delta - expected_delta).total_seconds()) < 10


class TestPasswordHashing:
    """Test password hashing functionality."""
    
    def test_hash_is_deterministic(self, auth_handler):
        """Test that hashing the same password twice produces different hashes."""
        password = "TestPassword123!"
        hash1 = auth_handler.hash_password(password)
        hash2 = auth_handler.hash_password(password)
        
        # Due to salt, hashes should be different
        assert hash1 != hash2
        # But both should verify correctly
        assert auth_handler.verify_password(password, hash1) is True
        assert auth_handler.verify_password(password, hash2) is True
    
    def test_hash_verification_with_wrong_password(self, auth_handler):
        """Test that wrong password fails verification."""
        password = "CorrectPassword123!"
        wrong_password = "WrongPassword456!"
        hashed = auth_handler.hash_password(password)
        
        assert auth_handler.verify_password(wrong_password, hashed) is False
    
    def test_hash_format(self, auth_handler):
        """Test that hash has correct format."""
        password = "TestPassword123!"
        hashed = auth_handler.hash_password(password)
        
        # Should be a valid bcrypt hash
        assert hashed.startswith("$2b$")
        # Should have 60 characters
        assert len(hashed) == 60
