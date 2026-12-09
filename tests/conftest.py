"""Shared pytest fixtures."""
import os
import sys

# Make the project root importable when pytest is run from anywhere.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest  # noqa: E402

from app import create_app  # noqa: E402
from app.models import db  # noqa: E402
from config import TestConfig  # noqa: E402


@pytest.fixture()
def app():
    """Create an isolated application with a fresh in-memory database."""
    application = create_app(TestConfig)
    with application.app_context():
        db.drop_all()
        db.create_all()
    yield application
    with application.app_context():
        db.drop_all()


@pytest.fixture()
def client(app):
    """Flask test client bound to the test app."""
    return app.test_client()
