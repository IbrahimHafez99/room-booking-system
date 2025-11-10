"""
Main Flask application entry point.
"""
from flask import Flask, jsonify
from flask_cors import CORS
from flasgger import Swagger
from .config import settings
from .common.filters import register_exception_handlers
from .common.middleware import register_logging_middleware
from .modules.auth import auth_bp
import logging

# from .modules.user import user_bp


def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)

    # Configuration
    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["DEBUG"] = settings.FLASK_DEBUG

    # CORS
    CORS(app, origins=settings.CORS_ORIGINS.split(","))

    # Logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    # Register middleware
    register_logging_middleware(app)

    # Register exception handlers
    register_exception_handlers(app)

    # Swagger API Documentation
    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": "apispec",
                "route": "/apispec.json",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/docs",
    }

    swagger_template = {
        "swagger": "2.0",
        "info": {
            "title": "Authentication & User Management API",
            "description": "RESTful API for authentication (registration, login, password reset) and user management.",
            "version": "1.0.0",
        },
        "securityDefinitions": {
            "bearerAuth": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": 'JWT Authorization header using the Bearer scheme. Example: "Bearer {token}"',
            }
        },
        "basePath": settings.API_PREFIX,
    }

    Swagger(app, config=swagger_config, template=swagger_template)

    # Health check endpoint
    @app.route("/health", methods=["GET"])
    def health_check():
        """
        Health check endpoint.
        ---
        tags:
          - Health
        responses:
          200:
            description: API is healthy
        """
        return jsonify({"success": True, "message": "API is running"}), 200

    # API root endpoint
    @app.route(settings.API_PREFIX, methods=["GET"])
    def api_root():
        """
        API root endpoint with available routes.
        ---
        tags:
          - Root
        responses:
          200:
            description: API information
        """
        return (
            jsonify(
                {
                    "success": True,
                    "message": "Authentication & User Management API",
                    "version": "1.0.0",
                    "endpoints": {
                        "auth": f"{settings.API_PREFIX}/auth",
                        # "users": f"{settings.API_PREFIX}/users",
                        "documentation": "/docs",
                    },
                }
            ),
            200,
        )

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix=f"{settings.API_PREFIX}/auth")
    # app.register_blueprint(user_bp, url_prefix=f"{settings.API_PREFIX}/users")

    return app


def main():
    """Run the Flask application."""
    app = create_app()
    app.run(host=settings.HOST, port=settings.PORT, debug=settings.FLASK_DEBUG)


if __name__ == "__main__":
    main()
