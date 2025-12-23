"""
Unit tests for authentication module.
Tests password hashing, token generation, and validation.
"""
import sys
from pathlib import Path

# Add services to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "services" / "api"))

import pytest
from datetime import timedelta
from jose import jwt

from auth import (
    get_password_hash,
    verify_password,
    create_access_token,
    SECRET_KEY,
    ALGORITHM
)


class TestPasswordHashing:
    """Test password hashing functionality."""
    
    def test_hash_password(self):
        """Test password hashing."""
        password = "TestPassword123!"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert len(hashed) > 0
        assert hashed.startswith("$2b$")  # bcrypt prefix
    
    def test_verify_password_correct(self):
        """Test password verification with correct password."""
        password = "TestPassword123!"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self):
        """Test password verification with incorrect password."""
        password = "TestPassword123!"
        wrong_password = "WrongPassword456!"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_different_hashes_for_same_password(self):
        """Test that same password produces different hashes (salt)."""
        password = "TestPassword123!"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        assert hash1 != hash2
        assert verify_password(password, hash1)
        assert verify_password(password, hash2)


class TestTokenGeneration:
    """Test JWT token generation and validation."""
    
    def test_create_token_with_default_expiration(self):
        """Test token creation with default expiration."""
        data = {"sub": "test@example.com", "user_id": 1}
        token = create_access_token(data)
        
        assert isinstance(token, str)
        assert len(token) > 0
        
        # Decode and verify
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["sub"] == "test@example.com"
        assert decoded["user_id"] == 1
        assert "exp" in decoded
    
    def test_create_token_with_custom_expiration(self):
        """Test token creation with custom expiration."""
        data = {"sub": "test@example.com"}
        expires_delta = timedelta(minutes=30)
        token = create_access_token(data, expires_delta=expires_delta)
        
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["sub"] == "test@example.com"
        assert "exp" in decoded
    
    def test_token_contains_all_data(self):
        """Test that token contains all provided data."""
        data = {
            "sub": "test@example.com",
            "user_id": 123,
            "is_admin": True,
            "custom_field": "test_value"
        }
        token = create_access_token(data)
        
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["sub"] == "test@example.com"
        assert decoded["user_id"] == 123
        assert decoded["is_admin"] is True
        assert decoded["custom_field"] == "test_value"
    
    def test_token_signature_verification(self):
        """Test that token signature is valid."""
        data = {"sub": "test@example.com"}
        token = create_access_token(data)
        
        # This should not raise an exception
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["sub"] == "test@example.com"
    
    def test_invalid_token_raises_error(self):
        """Test that invalid token raises error."""
        invalid_token = "invalid.token.here"
        
        with pytest.raises(Exception):
            jwt.decode(invalid_token, SECRET_KEY, algorithms=[ALGORITHM])


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
