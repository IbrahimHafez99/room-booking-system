"""
Pytest configuration and fixtures.
"""
import pytest
import os
import tempfile
from src.main import create_app
from src.providers.database import JSONDatabase


@pytest.fixture
def test_db():
    """Create a temporary test database."""
    fd, db_path = tempfile.mkstemp(suffix=".json")
    os.close(fd)

    db = JSONDatabase(db_path)
    yield db

    # Cleanup
    if os.path.exists(db_path):
        os.remove(db_path)


@pytest.fixture
def app():
    """Create a Flask app for testing."""
    app = create_app()
    app.config["TESTING"] = True
    return app


@pytest.fixture
def client(app):
    """Create a test client."""
    return app.test_client()


@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "email": "test@example.com",
        "username": "testuser",
        "password": "TestPassword123",
        "role": "attendee",
        "full_name": "Test User",
    }


@pytest.fixture
def sample_organiser_data():
    """Sample organiser data for testing."""
    return {
        "email": "organiser@example.com",
        "username": "organiser1",
        "password": "OrgPassword123",
        "role": "organiser",
        "full_name": "Test Organiser",
    }


@pytest.fixture
def sample_room_data():
    """Sample room data for testing."""
    return {
        "name": "Test Room",
        "capacity": 20,
        "description": "A test room",
        "facilities": ["projector", "whiteboard"],
    }


@pytest.fixture
def sample_booking_data():
    """Sample booking data for testing."""
    return {
        "title": "Test Meeting",
        "start_time": "2025-12-01T10:00:00",
        "end_time": "2025-12-01T11:00:00",
        "description": "A test meeting",
    }
