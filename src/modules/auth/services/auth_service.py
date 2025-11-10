"""Authentication service containing auth business logic."""
from typing import List
import uuid
import bcrypt
import jwt
from datetime import datetime, timedelta
from ..models import User
from ..repositories import UserRepository
from ..schemas import (
    RegisterRequest,
    LoginRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    UserResponse,
    LoginResponse,
    UpdateUserRoleRequest,
)
from ....common.exceptions import (
    ConflictException,
    NotFoundException,
    UnauthorizedException,
    BadRequestException,
)
from ....config import settings


class AuthService:
    """Service for authentication business logic."""

    def __init__(self):
        self.repository = UserRepository()

    def _hash_password(self, password: str) -> str:
        """Hash a password using bcrypt."""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

    def _verify_password(self, password: str, hashed_password: str) -> bool:
        """Verify a password against a hash."""
        return bcrypt.checkpw(
            password.encode("utf-8"), hashed_password.encode("utf-8")
        )

    def _generate_token(self, user: User) -> str:
        """Generate JWT token for a user."""
        payload = {
            "user_id": user.user_id,
            "email": user.email,
            "username": user.username,
            "role": user.role,
            "exp": datetime.utcnow()
            + timedelta(hours=settings.JWT_EXPIRATION_HOURS),
        }
        return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm="HS256")

    def register(self, request: RegisterRequest) -> UserResponse:
        """Register a new user. All new users are registered as 'attendee' by default."""
        # Check if email already exists
        if self.repository.exists_by_email(request.email):
            raise ConflictException("Email already registered")

        # Check if username already exists
        if self.repository.exists_by_username(request.username):
            raise ConflictException("Username already taken")

        # Create user with default role 'attendee'
        user = User(
            user_id=str(uuid.uuid4()),
            email=request.email,
            username=request.username,
            hashed_password=self._hash_password(request.password),
            role="attendee",  # Default role for all new users
            full_name=request.full_name,
        )

        created_user = self.repository.create(user)
        return UserResponse(**created_user.to_dict())

    def login(self, request: LoginRequest) -> LoginResponse:
        """Authenticate a user and return a token."""
        user = self.repository.find_by_email(request.email)
        if not user:
            raise UnauthorizedException("Invalid email or password")

        if not self._verify_password(request.password, user.hashed_password):
            raise UnauthorizedException("Invalid email or password")

        token = self._generate_token(user)
        return LoginResponse(
            access_token=token, user=UserResponse(**user.to_dict())
        )

    def forgot_password(self, request: ForgotPasswordRequest) -> dict:
        """Generate a password reset token for the user."""
        user = self.repository.find_by_email(request.email)
        if not user:
            # Don't reveal if email exists for security
            return {
                "message": "If the email exists, a password reset token has been generated"
            }

        # Generate reset token
        reset_token = str(uuid.uuid4())
        reset_token_expiry = (
            datetime.utcnow() + timedelta(hours=1)
        ).isoformat()

        # Update user with reset token
        updates = {
            "reset_token": reset_token,
            "reset_token_expiry": reset_token_expiry,
        }
        self.repository.update(user.user_id, updates)

        # In production, send this token via email
        return {
            "message": "Password reset token generated",
            "reset_token": reset_token,
        }

    def reset_password(self, request: ResetPasswordRequest) -> UserResponse:
        """Reset user password using reset token."""
        # Find user by reset token
        all_users = self.repository.find_all()
        user = None
        for u in all_users:
            if u.reset_token == request.reset_token:
                user = u
                break

        if not user:
            raise BadRequestException("Invalid or expired reset token")

        # Check if token is expired
        if not user.reset_token_expiry:
            raise BadRequestException("Invalid or expired reset token")

        token_expiry = datetime.fromisoformat(user.reset_token_expiry)
        if datetime.utcnow() > token_expiry:
            raise BadRequestException("Reset token has expired")

        # Update password and clear reset token
        updates = {
            "hashed_password": self._hash_password(request.new_password),
            "reset_token": None,
            "reset_token_expiry": None,
        }
        updated_user = self.repository.update(user.user_id, updates)

        if not updated_user:
            raise NotFoundException("User not found")

        return UserResponse(**updated_user.to_dict())

    def update_user_role(self, user_id: str, request: UpdateUserRoleRequest) -> UserResponse:
        """Update user role. Only super_admin can call this method."""
        user = self.repository.find_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        # Prevent changing super_admin's role
        if user.role == "super_admin":
            raise BadRequestException("Cannot change super_admin role")

        # Update role
        updates = {"role": request.role}
        updated_user = self.repository.update(user_id, updates)

        if not updated_user:
            raise NotFoundException("User not found")

        return UserResponse(**updated_user.to_dict())
