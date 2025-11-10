"""
Custom HTTP exceptions for the application.
"""


class HTTPException(Exception):
    """Base HTTP exception."""

    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class BadRequestException(HTTPException):
    """400 Bad Request exception."""

    def __init__(self, message: str = "Bad request"):
        super().__init__(message, 400)


class UnauthorizedException(HTTPException):
    """401 Unauthorized exception."""

    def __init__(self, message: str = "Unauthorized"):
        super().__init__(message, 401)


class ForbiddenException(HTTPException):
    """403 Forbidden exception."""

    def __init__(self, message: str = "Forbidden"):
        super().__init__(message, 403)


class NotFoundException(HTTPException):
    """404 Not Found exception."""

    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, 404)


class ConflictException(HTTPException):
    """409 Conflict exception."""

    def __init__(self, message: str = "Conflict"):
        super().__init__(message, 409)


class ValidationException(HTTPException):
    """422 Unprocessable Entity exception."""

    def __init__(self, message: str = "Validation failed", errors: dict = None):
        super().__init__(message, 422)
        self.errors = errors or {}


class InternalServerException(HTTPException):
    """500 Internal Server Error exception."""

    def __init__(self, message: str = "Internal server error"):
        super().__init__(message, 500)
