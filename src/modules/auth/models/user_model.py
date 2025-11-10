"""User domain model."""
from typing import Optional, Literal
from datetime import datetime


class User:
    """User entity representing a user in the system."""

    def __init__(
        self,
        user_id: str,
        email: str,
        username: str,
        hashed_password: str,
        role: Literal["attendee", "organiser", "super_admin"],
        full_name: Optional[str] = None,
        reset_token: Optional[str] = None,
        reset_token_expiry: Optional[str] = None,
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None,
    ):
        self.user_id = user_id
        self.email = email
        self.username = username
        self.hashed_password = hashed_password
        self.role = role
        self.full_name = full_name
        self.reset_token = reset_token
        self.reset_token_expiry = reset_token_expiry
        self.created_at = created_at or datetime.utcnow().isoformat()
        self.updated_at = updated_at or datetime.utcnow().isoformat()

    def to_dict(self) -> dict:
        """Convert user to dictionary."""
        return {
            "user_id": self.user_id,
            "email": self.email,
            "username": self.username,
            "hashed_password": self.hashed_password,
            "role": self.role,
            "full_name": self.full_name,
            "reset_token": self.reset_token,
            "reset_token_expiry": self.reset_token_expiry,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Create user from dictionary."""
        return cls(
            user_id=data["user_id"],
            email=data["email"],
            username=data["username"],
            hashed_password=data["hashed_password"],
            role=data["role"],
            full_name=data.get("full_name"),
            reset_token=data.get("reset_token"),
            reset_token_expiry=data.get("reset_token_expiry"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )
