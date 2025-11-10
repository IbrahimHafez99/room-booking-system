"""User repository for data access operations."""
from typing import List, Optional
from ..models import User
from ....providers import db


class UserRepository:
    """Repository for user data access operations."""

    COLLECTION_NAME = "users"

    def find_by_id(self, user_id: str) -> Optional[User]:
        """Find a user by ID."""
        data = db.find_one(self.COLLECTION_NAME, {"user_id": user_id})
        return User.from_dict(data) if data else None

    def find_by_email(self, email: str) -> Optional[User]:
        """Find a user by email."""
        data = db.find_one(self.COLLECTION_NAME, {"email": email})
        return User.from_dict(data) if data else None

    def find_by_username(self, username: str) -> Optional[User]:
        """Find a user by username."""
        data = db.find_one(self.COLLECTION_NAME, {"username": username})
        return User.from_dict(data) if data else None

    def create(self, user: User) -> User:
        """Create a new user."""
        db.insert_one(self.COLLECTION_NAME, user.to_dict())
        return user

    def update(self, user_id: str, updates: dict) -> Optional[User]:
        """Update a user by ID."""
        from datetime import datetime

        updates["updated_at"] = datetime.utcnow().isoformat()
        data = db.update_one(
            self.COLLECTION_NAME, {"user_id": user_id}, updates
        )
        return User.from_dict(data) if data else None

    def exists_by_email(self, email: str) -> bool:
        """Check if a user with the given email exists."""
        return db.count(self.COLLECTION_NAME, {"email": email}) > 0

    def exists_by_username(self, username: str) -> bool:
        """Check if a user with the given username exists."""
        return db.count(self.COLLECTION_NAME, {"username": username}) > 0

    def find_all(self) -> List[User]:
        """Find all users."""
        data = db.find_many(self.COLLECTION_NAME)
        return [User.from_dict(item) for item in data]
