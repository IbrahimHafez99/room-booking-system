"""
Unit tests for user validation schemas.
"""
import pytest
from pydantic import ValidationError
from src.modules.user.schemas import CreateUserRequest, UpdateUserRequest


class TestCreateUserRequest:
    """Test CreateUserRequest validation."""

    def test_valid_user_creation(self, sample_user_data):
        """Test creating a valid user."""
        user = CreateUserRequest(**sample_user_data)
        assert user.email == sample_user_data["email"]
        assert user.username == sample_user_data["username"]
        assert user.role == sample_user_data["role"]

    def test_invalid_email(self, sample_user_data):
        """Test invalid email format."""
        sample_user_data["email"] = "invalid-email"
        with pytest.raises(ValidationError) as exc_info:
            CreateUserRequest(**sample_user_data)
        assert "email" in str(exc_info.value).lower()

    def test_short_username(self, sample_user_data):
        """Test username that is too short."""
        sample_user_data["username"] = "ab"
        with pytest.raises(ValidationError) as exc_info:
            CreateUserRequest(**sample_user_data)
        assert "username" in str(exc_info.value).lower()

    def test_invalid_username_characters(self, sample_user_data):
        """Test username with invalid characters."""
        sample_user_data["username"] = "test-user!"
        with pytest.raises(ValidationError) as exc_info:
            CreateUserRequest(**sample_user_data)
        assert "letters, numbers, and underscores" in str(exc_info.value)

    def test_short_password(self, sample_user_data):
        """Test password that is too short."""
        sample_user_data["password"] = "Short1"
        with pytest.raises(ValidationError) as exc_info:
            CreateUserRequest(**sample_user_data)
        assert "password" in str(exc_info.value).lower()

    def test_password_missing_uppercase(self, sample_user_data):
        """Test password without uppercase letter."""
        sample_user_data["password"] = "password123"
        with pytest.raises(ValidationError) as exc_info:
            CreateUserRequest(**sample_user_data)
        assert "uppercase" in str(exc_info.value).lower()

    def test_password_missing_lowercase(self, sample_user_data):
        """Test password without lowercase letter."""
        sample_user_data["password"] = "PASSWORD123"
        with pytest.raises(ValidationError) as exc_info:
            CreateUserRequest(**sample_user_data)
        assert "lowercase" in str(exc_info.value).lower()

    def test_password_missing_digit(self, sample_user_data):
        """Test password without digit."""
        sample_user_data["password"] = "PasswordABC"
        with pytest.raises(ValidationError) as exc_info:
            CreateUserRequest(**sample_user_data)
        assert "digit" in str(exc_info.value).lower()

    def test_invalid_role(self, sample_user_data):
        """Test invalid role."""
        sample_user_data["role"] = "admin"
        with pytest.raises(ValidationError) as exc_info:
            CreateUserRequest(**sample_user_data)
        assert "role" in str(exc_info.value).lower()


class TestUpdateUserRequest:
    """Test UpdateUserRequest validation."""

    def test_valid_update(self):
        """Test valid user update."""
        update = UpdateUserRequest(
            email="newemail@example.com", full_name="New Name"
        )
        assert update.email == "newemail@example.com"
        assert update.full_name == "New Name"

    def test_empty_update(self):
        """Test empty update (all fields optional)."""
        update = UpdateUserRequest()
        assert update.email is None
        assert update.username is None
        assert update.full_name is None

    def test_invalid_username_characters(self):
        """Test username with invalid characters in update."""
        with pytest.raises(ValidationError) as exc_info:
            UpdateUserRequest(username="invalid-name!")
        assert "letters, numbers, and underscores" in str(exc_info.value)
