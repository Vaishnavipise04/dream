"""Flask application factory.

The factory pattern keeps the app configuration flexible (development,
testing, production) and avoids circular imports.
"""
import os
from datetime import datetime

from flask import Flask, jsonify, render_template, request

from config import Config


def create_app(config_object=None):
    """Create and configure the Flask application."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_object or Config)

    # Guarantee the instance folder exists (used for the SQLite database).
    os.makedirs(app.instance_path, exist_ok=True)

    # Import extensions and blueprints here to avoid circular imports.
    from app.models import db
    from app.routes.api_routes import api_bp
    from app.routes.web_routes import web_bp

    db.init_app(app)

    # Make sure tables exist on first run (idempotent and safe).
    with app.app_context():
        db.create_all()

    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp)

    _register_template_globals(app)
    _register_error_handlers(app)
    _register_cli(app)

    return app


def _register_template_globals(app):
    """Expose shared values to every Jinja2 template."""

    @app.context_processor
    def inject_globals():
        return {
            "app_name": app.config.get("APP_NAME", "Dream"),
            "app_subtitle": app.config.get("APP_SUBTITLE", "Course Inquiry Tracker"),
            "current_date": datetime.now().strftime("%A, %d %B %Y"),
            "current_year": datetime.now().year,
        }


def _register_error_handlers(app):
    """Return JSON for API errors and friendly pages for the web UI."""

    def _wants_json():
        return request.path.startswith("/api")

    @app.errorhandler(404)
    def not_found(error):
        if _wants_json():
            return jsonify({"error": "Resource not found."}), 404
        return render_template("error.html", code=404, message="Page not found."), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        if _wants_json():
            return jsonify({"error": "Method not allowed."}), 405
        return render_template(
            "error.html", code=405, message="Method not allowed."
        ), 405

    @app.errorhandler(500)
    def internal_error(error):
        from app.models import db

        db.session.rollback()
        if _wants_json():
            return jsonify({"error": "Internal server error."}), 500
        return render_template(
            "error.html", code=500, message="Something went wrong on our side."
        ), 500


def _register_cli(app):
    """Small helper commands available through the Flask CLI."""
    import click

    from app.models import db

    @app.cli.command("init-db")
    def init_db():
        """Create all database tables."""
        db.create_all()
        click.echo("Database tables created successfully.")

    @app.cli.command("seed")
    def seed():
        """Insert a few sample inquiries for a quick demo."""
        from app.services import inquiry_service as service

        samples = [
            {"student_name": "Vaishnavi Pise", "phone": "9876543210", "course_name": "Python Full Stack"},
            {"student_name": "Rohit Kulkarni", "phone": "9812345678", "course_name": "Data Science"},
            {"student_name": "Sneha Patil", "phone": "9765432109", "course_name": "Java Full Stack"},
        ]
        created = 0
        for item in samples:
            try:
                inquiry = service.create_inquiry(item)
                if inquiry.status == "New":
                    # Mark one sample as enrolled for a richer dashboard demo.
                    if created == 1:
                        service.update_status(inquiry.id, "Enrolled")
                created += 1
            except Exception:  # noqa: BLE001 - seeding should never crash the CLI
                db.session.rollback()
        click.echo(f"Seeded {created} sample inquiries.")
