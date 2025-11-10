"""Authentication controller for handling HTTP requests."""
from flask import Blueprint, request, jsonify
from ..services import AuthService
from ..schemas import (
    RegisterRequest,
    LoginRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    UpdateUserRoleRequest,
)
from ....common.decorators import require_roles


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
auth_service = AuthService()


@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Register a new user. All new users are registered as 'attendee' by default.
    ---
    tags:
      - Authentication
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required:
              - email
              - username
              - password
            properties:
              email:
                type: string
                format: email
                example: user@example.com
              username:
                type: string
                minLength: 3
                maxLength: 30
                example: johndoe
              password:
                type: string
                minLength: 8
                example: Password123
              full_name:
                type: string
                example: John Doe
    responses:
      201:
        description: User registered successfully with role 'attendee'
      409:
        description: Email or username already exists
      422:
        description: Validation error
    """
    data = RegisterRequest(**request.json)
    result = auth_service.register(data)
    return jsonify({"success": True, "data": result.model_dump()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    User login.
    ---
    tags:
      - Authentication
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required:
              - email
              - password
            properties:
              email:
                type: string
                format: email
                example: user@example.com
              password:
                type: string
                example: Password123
    responses:
      200:
        description: Login successful
      401:
        description: Invalid credentials
    """
    data = LoginRequest(**request.json)
    result = auth_service.login(data)
    return jsonify({"success": True, "data": result.model_dump()}), 200


@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    """
    Request password reset token.
    ---
    tags:
      - Authentication
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required:
              - email
            properties:
              email:
                type: string
                format: email
                example: user@example.com
    responses:
      200:
        description: Password reset token generated
      422:
        description: Validation error
    """
    data = ForgotPasswordRequest(**request.json)
    result = auth_service.forgot_password(data)
    return jsonify({"success": True, **result}), 200


@auth_bp.route("/reset-password", methods=["POST"])
def reset_password():
    """
    Reset password using reset token.
    ---
    tags:
      - Authentication
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required:
              - reset_token
              - new_password
            properties:
              reset_token:
                type: string
                example: "550e8400-e29b-41d4-a716-446655440000"
              new_password:
                type: string
                minLength: 8
                example: "NewPassword123"
    responses:
      200:
        description: Password reset successfully
      400:
        description: Invalid or expired token
      422:
        description: Validation error
    """
    data = ResetPasswordRequest(**request.json)
    result = auth_service.reset_password(data)
    return jsonify({"success": True, "data": result.model_dump()}), 200


@auth_bp.route("/users/<user_id>/role", methods=["PUT"])
@require_roles("super_admin")
def update_user_role(user_id: str):
    """
    Update user role (super_admin only).
    ---
    tags:
      - Authentication
    parameters:
      - name: user_id
        in: path
        required: true
        schema:
          type: string
        description: ID of the user to update
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required:
              - role
            properties:
              role:
                type: string
                enum: [attendee, organiser]
                example: organiser
    responses:
      200:
        description: User role updated successfully
      400:
        description: Cannot change super_admin role
      403:
        description: Only super_admin can update roles
      404:
        description: User not found
    security:
      - bearerAuth: []
    """
    data = UpdateUserRoleRequest(**request.json)
    result = auth_service.update_user_role(user_id, data)
    return jsonify({"success": True, "data": result.model_dump(), "message": "User role updated successfully"}), 200
