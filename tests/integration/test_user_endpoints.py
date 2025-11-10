"""
Integration tests for user API endpoints.
"""
import pytest


class TestUserRegistration:
    """Test user registration endpoints."""

    def test_register_user_success(self, client, sample_user_data):
        """Test successful user registration."""
        response = client.post("/api/v1/users/register", json=sample_user_data)
        assert response.status_code == 201
        data = response.get_json()
        assert data["success"] is True
        assert "data" in data
        assert data["data"]["email"] == sample_user_data["email"]
        assert data["data"]["username"] == sample_user_data["username"]
        assert "hashed_password" not in data["data"]

    def test_register_duplicate_email(self, client, sample_user_data):
        """Test registration with duplicate email."""
        # Register first user
        client.post("/api/v1/users/register", json=sample_user_data)

        # Try to register with same email
        response = client.post("/api/v1/users/register", json=sample_user_data)
        assert response.status_code == 409
        data = response.get_json()
        assert data["success"] is False
        assert "email" in data["message"].lower()

    def test_register_invalid_email(self, client, sample_user_data):
        """Test registration with invalid email."""
        sample_user_data["email"] = "invalid-email"
        response = client.post("/api/v1/users/register", json=sample_user_data)
        assert response.status_code == 422
        data = response.get_json()
        assert data["success"] is False

    def test_register_weak_password(self, client, sample_user_data):
        """Test registration with weak password."""
        sample_user_data["password"] = "weak"
        response = client.post("/api/v1/users/register", json=sample_user_data)
        assert response.status_code == 422


class TestUserLogin:
    """Test user login endpoints."""

    def test_login_success(self, client, sample_user_data):
        """Test successful login."""
        # Register user first
        client.post("/api/v1/users/register", json=sample_user_data)

        # Login
        login_data = {
            "email": sample_user_data["email"],
            "password": sample_user_data["password"],
        }
        response = client.post("/api/v1/users/login", json=login_data)
        assert response.status_code == 200
        data = response.get_json()
        assert data["success"] is True
        assert "access_token" in data["data"]
        assert data["data"]["token_type"] == "Bearer"
        assert "user" in data["data"]

    def test_login_invalid_email(self, client):
        """Test login with invalid email."""
        login_data = {"email": "nonexistent@example.com", "password": "Password123"}
        response = client.post("/api/v1/users/login", json=login_data)
        assert response.status_code == 401

    def test_login_wrong_password(self, client, sample_user_data):
        """Test login with wrong password."""
        # Register user first
        client.post("/api/v1/users/register", json=sample_user_data)

        # Try login with wrong password
        login_data = {
            "email": sample_user_data["email"],
            "password": "WrongPassword123",
        }
        response = client.post("/api/v1/users/login", json=login_data)
        assert response.status_code == 401


class TestUserProfile:
    """Test user profile endpoints."""

    def test_get_current_user(self, client, sample_user_data):
        """Test getting current user profile."""
        # Register and login
        client.post("/api/v1/users/register", json=sample_user_data)
        login_response = client.post(
            "/api/v1/users/login",
            json={
                "email": sample_user_data["email"],
                "password": sample_user_data["password"],
            },
        )
        token = login_response.get_json()["data"]["access_token"]

        # Get profile
        response = client.get(
            "/api/v1/users/me", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["success"] is True
        assert data["data"]["email"] == sample_user_data["email"]

    def test_get_current_user_unauthorized(self, client):
        """Test getting profile without authentication."""
        response = client.get("/api/v1/users/me")
        assert response.status_code == 401

    def test_update_current_user(self, client, sample_user_data):
        """Test updating current user profile."""
        # Register and login
        client.post("/api/v1/users/register", json=sample_user_data)
        login_response = client.post(
            "/api/v1/users/login",
            json={
                "email": sample_user_data["email"],
                "password": sample_user_data["password"],
            },
        )
        token = login_response.get_json()["data"]["access_token"]

        # Update profile
        update_data = {"full_name": "Updated Name"}
        response = client.put(
            "/api/v1/users/me",
            json=update_data,
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["success"] is True
        assert data["data"]["full_name"] == "Updated Name"


class TestRoleBasedAccess:
    """Test role-based access control."""

    def test_attendee_cannot_get_all_users(self, client, sample_user_data):
        """Test that attendee cannot access all users list."""
        # Register attendee and login
        client.post("/api/v1/users/register", json=sample_user_data)
        login_response = client.post(
            "/api/v1/users/login",
            json={
                "email": sample_user_data["email"],
                "password": sample_user_data["password"],
            },
        )
        token = login_response.get_json()["data"]["access_token"]

        # Try to get all users
        response = client.get(
            "/api/v1/users", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 403

    def test_organiser_can_get_all_users(self, client, sample_organiser_data):
        """Test that organiser can access all users list."""
        # Register organiser and login
        client.post("/api/v1/users/register", json=sample_organiser_data)
        login_response = client.post(
            "/api/v1/users/login",
            json={
                "email": sample_organiser_data["email"],
                "password": sample_organiser_data["password"],
            },
        )
        token = login_response.get_json()["data"]["access_token"]

        # Get all users
        response = client.get(
            "/api/v1/users", headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["success"] is True
        assert "data" in data
