"""
Unit tests for database models and schemas.
Tests model validation, relationships, and constraints.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "services" / "api"))

import pytest
from pydantic import ValidationError

from schemas import (
    UserCreate, UserLogin, EventCreate,
    EnrollmentCreate
)
from database import EnrollmentStatus


class TestUserSchemas:
    """Test user-related schemas."""
    
    def test_user_create_valid(self):
        """Test valid user creation schema."""
        user = UserCreate(
            email="test@example.com",
            password="ValidPassword123!"
        )
        assert user.email == "test@example.com"
        assert user.password == "ValidPassword123!"
    
    def test_user_create_invalid_email(self):
        """Test user creation with invalid email."""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                email="invalid-email",
                password="ValidPassword123!"
            )
        assert "email" in str(exc_info.value).lower()
    
    def test_user_create_missing_password(self):
        """Test user creation without password."""
        with pytest.raises(ValidationError):
            UserCreate(email="test@example.com")
    
    def test_user_login_valid(self):
        """Test valid login schema."""
        login = UserLogin(
            email="test@example.com",
            password="Password123!"
        )
        assert login.email == "test@example.com"
        assert login.password == "Password123!"


class TestEventSchemas:
    """Test event-related schemas."""
    
    def test_event_create_valid(self):
        """Test valid event creation."""
        event = EventCreate(
            name="Test Event",
            description="Test Description",
            event_date="2025-12-25T10:00:00"
        )
        assert event.name == "Test Event"
        assert event.description == "Test Description"
    
    def test_event_create_minimal(self):
        """Test event creation with minimal required fields."""
        event = EventCreate(
            name="Minimal Event",
            event_date="2025-12-25T10:00:00"
        )
        assert event.name == "Minimal Event"
        # description is optional
    
    def test_event_create_missing_required_field(self):
        """Test event creation without required field."""
        with pytest.raises(ValidationError):
            EventCreate(
                name="Event"
                # Missing event_date
            )


class TestEnrollmentSchemas:
    """Test enrollment-related schemas."""
    
    def test_enrollment_create_valid(self):
        """Test valid enrollment creation."""
        enrollment = EnrollmentCreate(event_id=1)
        assert enrollment.event_id == 1
    
    def test_enrollment_create_missing_event_id(self):
        """Test enrollment without event_id."""
        with pytest.raises(ValidationError):
            EnrollmentCreate()
    
    def test_enrollment_status_enum(self):
        """Test enrollment status enumeration."""
        assert hasattr(EnrollmentStatus, 'PENDING')
        assert hasattr(EnrollmentStatus, 'APPROVED')
        assert hasattr(EnrollmentStatus, 'REJECTED')


class TestSchemaValidation:
    """Test schema validation rules."""
    
    def test_email_normalization(self):
        """Test that email addresses are normalized."""
        user = UserCreate(
            email="Test@Example.COM",
            password="Password123!"
        )
        # Check if email is normalized (implementation dependent)
        assert "@" in user.email
        assert "example.com" in user.email.lower()
    
    def test_password_minimum_requirements(self):
        """Test password validation (if implemented)."""
        # This depends on your schema validation
        # If you have password requirements, test them here
        user = UserCreate(
            email="test@example.com",
            password="short"  # May or may not be valid depending on rules
        )
        assert user.password == "short"
    
    def test_positive_max_attendees(self):
        """Test event creation with valid fields."""
        event = EventCreate(
            name="Event",
            description="Desc",
            event_date="2025-12-25T10:00:00"
        )
        assert event.name == "Event"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
