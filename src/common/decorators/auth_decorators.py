"""
Authentication and authorization decorators.
"""
from functools import wraps
from flask import request
import jwt
from ..exceptions import UnauthorizedException, ForbiddenException
from ...config import settings


def extract_token_from_header():
    """Extract JWT token from Authorization header."""
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise UnauthorizedException("No authorization token provided")

    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise UnauthorizedException("Invalid authorization header format")

    return parts[1]


def decode_token(token: str) -> dict:
    """Decode and verify JWT token."""
    try:
        payload = jwt.decode(
            token, settings.JWT_SECRET_KEY, algorithms=["HS256"]
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException("Token has expired")
    except jwt.InvalidTokenError:
        raise UnauthorizedException("Invalid token")


def require_auth(f):
    """Decorator to require authentication."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = extract_token_from_header()
        payload = decode_token(token)
        request.user = payload
        return f(*args, **kwargs)

    return decorated_function


def require_roles(*allowed_roles):
    """Decorator to require specific roles."""

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            token = extract_token_from_header()
            payload = decode_token(token)
            request.user = payload

            user_role = payload.get("role")
            if user_role not in allowed_roles:
                raise ForbiddenException(
                    f"Access denied. Required roles: {', '.join(allowed_roles)}"
                )

            return f(*args, **kwargs)

        return decorated_function

    return decorator
