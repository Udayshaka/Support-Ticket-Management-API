"""
Application entry point for the Support Ticket Management API.

Run locally with:
    python app.py

This creates the Flask app, registers the API blueprint under /api, wires up
JSON error handlers, and (when run directly) ensures the database tables exist.
"""
from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from config import Config
from models import db
from routes import api


def create_app(config_object=Config):
    """Application factory."""
    app = Flask(__name__)
    app.config.from_object(config_object)
    app.json.sort_keys = False  # preserve key order in JSON responses

    # Initialize extensions
    db.init_app(app)

    # Register routes
    app.register_blueprint(api, url_prefix="/api")

    # Root route: basic API information
    @app.route("/")
    def index():
        return jsonify(
            {
                "success": True,
                "message": "Support Ticket Management API",
                "version": "1.0.0",
                "base_url": "/api",
                "endpoints": {
                    "health": "GET /api/health",
                    "register": "POST /api/register",
                    "login": "POST /api/login",
                    "list_users": "GET /api/users",
                    "create_ticket": "POST /api/tickets",
                    "list_tickets": "GET /api/tickets",
                    "get_ticket": "GET /api/tickets/<id>",
                    "update_ticket": "PUT /api/tickets/<id>",
                    "delete_ticket": "DELETE /api/tickets/<id>",
                    "assign_ticket": "PUT /api/tickets/<id>/assign",
                    "change_status": "PUT /api/tickets/<id>/status",
                    "search_by_status": "GET /api/tickets/search/status/<status>",
                    "search_by_priority": "GET /api/tickets/search/priority/<priority>",
                },
            }
        )

    # ---- JSON error handlers ----
    @app.errorhandler(HTTPException)
    def handle_http_exception(exc):
        """Return any HTTP error (404, 405, etc.) as JSON."""
        return (
            jsonify({"success": False, "error": exc.description or exc.name}),
            exc.code,
        )

    @app.errorhandler(Exception)
    def handle_unexpected_exception(exc):
        """Roll back the session and return a generic 500 for unexpected errors."""
        db.session.rollback()
        app.logger.exception("Unhandled exception: %s", exc)
        return jsonify({"success": False, "error": "Internal server error."}), 500

    return app


# Module-level app for WSGI servers / tooling.
# (No DB connection is opened at import time; SQLAlchemy connects lazily.)
app = create_app()


if __name__ == "__main__":
    # Ensure tables exist when running directly. The database itself must already
    # exist (create it by importing schema.sql, which also creates the tables).
    with app.app_context():
        db.create_all()
    app.run(debug=True, host="0.0.0.0", port=5000)
