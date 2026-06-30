"""
Application configuration.

Reads settings from environment variables (optionally from a local .env file)
and falls back to sensible defaults for local development.
"""
import os
from urllib.parse import quote_plus

try:
    # Optional: load variables from a .env file if python-dotenv is installed.
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # pragma: no cover - dotenv is optional
    pass


class Config:
    """Base configuration using a MySQL database."""

    # --- MySQL connection settings ---
    MYSQL_USER = os.environ.get("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "root")
    MYSQL_HOST = os.environ.get("MYSQL_HOST", "localhost")
    MYSQL_PORT = os.environ.get("MYSQL_PORT", "3306")
    MYSQL_DB = os.environ.get("MYSQL_DB", "support_ticket_db")

    # Password is URL-encoded so special characters (e.g. @, #, /) work in the URI.
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{MYSQL_USER}:{quote_plus(MYSQL_PASSWORD)}"
        f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    )

    # --- SQLAlchemy settings ---
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,  # reconnect automatically if a connection goes stale
        "pool_recycle": 280,
    }

    # --- Flask settings ---
    JSON_SORT_KEYS = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret-key")
