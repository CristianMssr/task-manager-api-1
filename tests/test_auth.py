import pytest
from fastapi.testclient import TestClient


class TestAuth:
    """Test authentication endpoints."""

    def test_register_user_success(self, client: TestClient):
        """Test successful user registration."""
        response = client.post(
            "/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "newpass123"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@example.com"
        assert "id" in data
        assert "password" not in data  # Password should not be in response

    def test_register_user_invalid_email(self, client: TestClient):
        """Test registration with invalid email."""
        response = client.post(
            "/auth/register",
            json={
                "email": "invalid-email",
                "password": "validpass123"
            }
        )
        
        assert response.status_code == 422  # Validation error

    def test_login_success(self, client: TestClient):
        """Test successful login."""
        # Register user first
        client.post(
            "/auth/register",
            json={
                "email": "loginuser@example.com",
                "password": "loginpass123"
            }
        )
        
        # Login
        response = client.post(
            "/auth/login-json",
            json={
                "email": "loginuser@example.com",
                "password": "loginpass123"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_invalid_credentials(self, client: TestClient):
        """Test login with invalid credentials."""
        response = client.post(
            "/auth/login-json",
            json={
                "email": "nonexistent@example.com",
                "password": "wrongpass"
            }
        )
        
        assert response.status_code == 401
        assert "Incorrect email or password" in response.json()["detail"]
