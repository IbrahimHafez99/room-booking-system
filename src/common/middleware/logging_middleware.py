"""
Request logging middleware.
"""
import time
from flask import request
import logging

logger = logging.getLogger(__name__)


def register_logging_middleware(app):
    """Register request logging middleware."""

    @app.before_request
    def log_request():
        """Log incoming requests."""
        request.start_time = time.time()
        logger.info(f"[{request.method}] {request.path}")

    @app.after_request
    def log_response(response):
        """Log outgoing responses."""
        duration = time.time() - request.start_time
        logger.info(
            f"[{request.method}] {request.path} - {response.status_code} ({duration:.3f}s)"
        )
        return response
