"""
Integration tests for API endpoints.
Tests complete API workflows with real HTTP requests.
Uses environment-based configuration.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
import requests
import time
from conftest import config


class TestAuthEndpoints:
    """Integration tests for authentication endpoints."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test configuration."""
        self.api_url = config.api_url
        self.timeout = config.api_timeout
        
        # Generate unique test data
        self.timestamp = int(time.time())
        self.test_email = f"test_{self.timestamp}@{config.test_data.get('test_email_domain', 'example.com')}"
        self.test_password = "IntegrationTest123!"
    
    def test_register_new_user(self):
        """Test user registration endpoint."""
        response = requests.post(
            f"{self.api_url}/api/auth/register",
            json={
                "email": self.test_email,
                "password": self.test_password
            },
            timeout=self.timeout
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == self.test_email
        assert "id" in data
        assert data["is_admin"] is False
    
    def test_register_duplicate_email(self):
        """Test that duplicate email registration fails."""
        # First registration
        requests.post(
            f"{self.api_url}/api/auth/register",
            json={
                "email": self.test_email,
                "password": self.test_password
            },
            timeout=self.timeout
        )
        
        # Second registration (should fail)
        response = requests.post(
            f"{self.api_url}/api/auth/register",
            json={
                "email": self.test_email,
                "password": self.test_password
            },
            timeout=self.timeout
        )
        
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()
    
    def test_login_success(self):
        """Test successful login."""
        # Register user first
        requests.post(
            f"{self.api_url}/api/auth/register",
            json={
                "email": self.test_email,
                "password": self.test_password
            },
            timeout=self.timeout
        )
        
        # Login
        response = requests.post(
            f"{self.api_url}/api/auth/login",
            json={
                "email": self.test_email,
                "password": self.test_password
            },
            timeout=self.timeout
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_login_wrong_password(self):
        """Test login with wrong password."""
        # Register user first
        requests.post(
            f"{self.api_url}/api/auth/register",
            json={
                "email": self.test_email,
                "password": self.test_password
            },
            timeout=self.timeout
        )
        
        # Login with wrong password
        response = requests.post(
            f"{self.api_url}/api/auth/login",
            json={
                "email": self.test_email,
                "password": "WrongPassword123!"
            },
            timeout=self.timeout
        )
        
        assert response.status_code == 401
    
    def test_login_nonexistent_user(self):
        """Test login with non-existent user."""
        response = requests.post(
            f"{self.api_url}/api/auth/login",
            json={
                "email": f"nonexistent_{self.timestamp}@example.com",
                "password": "SomePassword123!"
            },
            timeout=self.timeout
        )
        
        assert response.status_code == 401


class TestEventEndpoints:
    """Integration tests for event endpoints."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test configuration and authentication."""
        self.api_url = config.api_url
        self.timeout = config.api_timeout
        
        # Use admin credentials if available
        admin_email = config.test_data.get('admin_email', 'admin@example.com')
        admin_password = config.test_data.get('admin_password', 'admin123')
        
        # Try to login as admin
        try:
            response = requests.post(
                f"{self.api_url}/api/auth/login",
                json={
                    "email": admin_email,
                    "password": admin_password
                },
                timeout=self.timeout
            )
            if response.status_code == 200:
                self.admin_token = response.json()["access_token"]
            else:
                self.admin_token = None
        except:
            self.admin_token = None
    
    def test_list_events_public(self):
        """Test listing events without authentication."""
        response = requests.get(
            f"{self.api_url}/api/events",
            timeout=self.timeout
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_event_by_id(self):
        """Test getting a specific event by ID."""
        # Get list of events first
        response = requests.get(
            f"{self.api_url}/api/events",
            timeout=self.timeout
        )
        events = response.json()
        
        if len(events) > 0:
            event_id = events[0]["id"]
            
            # Get specific event
            response = requests.get(
                f"{self.api_url}/api/events/{event_id}",
                timeout=self.timeout
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == event_id
            assert "title" in data
            assert "description" in data
    
    def test_get_nonexistent_event(self):
        """Test getting non-existent event."""
        response = requests.get(
            f"{self.api_url}/api/events/99999",
            timeout=self.timeout
        )
        
        assert response.status_code == 404
    
    @pytest.mark.skipif(not config.test_data.get('admin_email'), reason="Admin credentials not configured")
    def test_create_event_as_admin(self):
        """Test event creation by admin user."""
        if not self.admin_token:
            pytest.skip("Admin authentication failed")
        
        timestamp = int(time.time())
        response = requests.post(
            f"{self.api_url}/api/events",
            json={
                "title": f"Integration Test Event {timestamp}",
                "description": "Test event created by integration test",
                "location": "Test Location",
                "event_date": "2025-12-31T18:00:00",
                "max_attendees": 50
            },
            headers={"Authorization": f"Bearer {self.admin_token}"},
            timeout=self.timeout
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == f"Integration Test Event {timestamp}"
        assert data["max_attendees"] == 50


class TestEnrollmentEndpoints:
    """Integration tests for enrollment endpoints."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test configuration and create test user."""
        self.api_url = config.api_url
        self.timeout = config.api_timeout
        
        # Register and login test user
        timestamp = int(time.time())
        self.test_email = f"enroll_test_{timestamp}@example.com"
        self.test_password = "EnrollTest123!"
        
        # Register
        requests.post(
            f"{self.api_url}/api/auth/register",
            json={
                "email": self.test_email,
                "password": self.test_password
            },
            timeout=self.timeout
        )
        
        # Login
        response = requests.post(
            f"{self.api_url}/api/auth/login",
            json={
                "email": self.test_email,
                "password": self.test_password
            },
            timeout=self.timeout
        )
        self.user_token = response.json()["access_token"]
    
    def test_enroll_in_event(self):
        """Test enrolling in an event."""
        # Get an available event
        response = requests.get(
            f"{self.api_url}/api/events",
            timeout=self.timeout
        )
        events = response.json()
        
        if len(events) > 0:
            event_id = events[0]["id"]
            
            # Enroll
            response = requests.post(
                f"{self.api_url}/api/enrollments",
                json={"event_id": event_id},
                headers={"Authorization": f"Bearer {self.user_token}"},
                timeout=self.timeout
            )
            
            assert response.status_code == 201
            data = response.json()
            assert data["event_id"] == event_id
            assert data["status"] == "PENDING"
    
    def test_list_my_enrollments(self):
        """Test listing user's enrollments."""
        response = requests.get(
            f"{self.api_url}/api/enrollments",
            headers={"Authorization": f"Bearer {self.user_token}"},
            timeout=self.timeout
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_enroll_without_auth(self):
        """Test that enrollment requires authentication."""
        response = requests.post(
            f"{self.api_url}/api/enrollments",
            json={"event_id": 1},
            timeout=self.timeout
        )
        
        assert response.status_code == 403


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
