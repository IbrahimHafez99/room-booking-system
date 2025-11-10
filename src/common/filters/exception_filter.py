"""
Global exception handlers for Flask application.
"""
from flask import jsonify
from werkzeug.exceptions import HTTPException as WerkzeugHTTPException
from pydantic import ValidationError
from ..exceptions import HTTPException, ValidationException


def register_exception_handlers(app):
    """Register global exception handlers."""

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """Handle custom HTTP exceptions."""
        response = {
            "success": False,
            "message": error.message,
            "statusCode": error.status_code,
        }
        if isinstance(error, ValidationException) and error.errors:
            response["errors"] = error.errors
        return jsonify(response), error.status_code

    @app.errorhandler(ValidationError)
    def handle_pydantic_validation_error(error):
        """Handle Pydantic validation errors."""
        errors = {}
        for err in error.errors():
            field = ".".join(str(x) for x in err["loc"])
            errors[field] = err["msg"]

        response = {
            "success": False,
            "message": "Validation failed",
            "statusCode": 422,
            "errors": errors,
        }
        return jsonify(response), 422

    @app.errorhandler(WerkzeugHTTPException)
    def handle_werkzeug_exception(error):
        """Handle Werkzeug HTTP exceptions."""
        response = {
            "success": False,
            "message": error.description,
            "statusCode": error.code,
        }
        return jsonify(response), error.code

    @app.errorhandler(Exception)
    def handle_generic_exception(error):
        """Handle all other exceptions."""
        app.logger.error(f"Unhandled exception: {str(error)}", exc_info=True)
        response = {
            "success": False,
            "message": "Internal server error",
            "statusCode": 500,
        }
        if app.config.get("DEBUG"):
            response["debug"] = str(error)
        return jsonify(response), 500
