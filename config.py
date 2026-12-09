"""Application configuration.

Keeping configuration in one place makes it easy to switch between
development, testing and production without touching application code.
"""
import os

from sqlalchemy.pool import StaticPool

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")


class Config:
    """Base (development) configuration."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///" + os.path.join(INSTANCE_DIR, "inquiries.db"),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Default application name shown in the UI.
    APP_NAME = "Dream"
    APP_SUBTITLE = "Course Inquiry Tracker"


class TestConfig(Config):
    """Configuration used by the automated test suite."""

    TESTING = True
    WTF_CSRF_ENABLED = False

    # In-memory SQLite shared across connections for the duration of a test.
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_ENGINE_OPTIONS = {
        "connect_args": {"check_same_thread": False},
        "poolclass": StaticPool,
    }
