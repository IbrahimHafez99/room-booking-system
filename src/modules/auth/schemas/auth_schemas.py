"""Authentication request/response schemas with validation."""
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, Literal
import re


class RegisterRequest(BaseModel):
    """Schema for user registration with validation."""

    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["user@example.com"],
    )
    username: str = Field(
        ...,
        min_length=3,
        max_length=30,
        description="Unique username (3-30 characters)",
        examples=["john_doe"],
    )
    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="Password (minimum 8 characters)",
    )
    full_name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=100,
        description="User's full name",
        examples=["John Doe"],
    )

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        """Validate username format."""
        if not re.match(r"^[a-zA-Z0-9_]+$", v):
            raise ValueError(
                "Username can only contain letters, numbers, and underscores"
            )
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password strength."""
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class LoginRequest(BaseModel):
    """Schema for user login."""

    email: EmailStr = Field(
        ...,
        description="User's email address",
    )
    password: str = Field(
        ...,
        description="User's password",
    )


class ForgotPasswordRequest(BaseModel):
    """Schema for forgot password request."""

    email: EmailStr = Field(
        ...,
        description="User's email address",
    )


class ResetPasswordRequest(BaseModel):
    """Schema for reset password request."""

    reset_token: str = Field(
        ...,
        description="Password reset token",
    )
    new_password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="New password (minimum 8 characters)",
    )

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password strength."""
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class UserResponse(BaseModel):
    """Schema for user response (excludes sensitive data)."""

    user_id: str
    email: str
    username: str
    role: Literal["attendee", "organiser", "super_admin"]
    full_name: Optional[str] = None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class UpdateUserRoleRequest(BaseModel):
    """Schema for super_admin updating user roles."""

    role: Literal["attendee", "organiser"] = Field(
        ...,
        description="New role for the user (super_admin can only assign attendee or organiser)"
    )


class LoginResponse(BaseModel):
    """Schema for login response."""

    access_token: str
    token_type: str = "Bearer"
    user: UserResponse
