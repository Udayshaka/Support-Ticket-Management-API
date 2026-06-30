"""
Database models for the Support Ticket Management API.

Defines the SQLAlchemy `db` instance and the two tables used by the app:
`User` and `Ticket`. Passwords are stored as salted hashes (never in plain text)
using Werkzeug's security helpers.
"""
from datetime import datetime

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


class User(db.Model):
    """A registered user who can create or be assigned tickets."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")

    # Two relationships to Ticket: tickets the user created, and tickets assigned to them.
    created_tickets = db.relationship(
        "Ticket",
        backref="creator",
        foreign_keys="Ticket.created_by",
        lazy=True,
    )
    assigned_tickets = db.relationship(
        "Ticket",
        backref="assignee",
        foreign_keys="Ticket.assigned_to",
        lazy=True,
    )

    def set_password(self, raw_password):
        """Hash and store the given plain-text password."""
        self.password = generate_password_hash(raw_password, method="pbkdf2:sha256")

    def check_password(self, raw_password):
        """Return True if the given plain-text password matches the stored hash."""
        return check_password_hash(self.password, raw_password)

    def to_dict(self):
        """Serialize the user to a JSON-safe dict (never exposes the password)."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
        }

    def __repr__(self):
        return f"<User id={self.id} email={self.email!r}>"


class Ticket(db.Model):
    """A support ticket raised by a user."""

    __tablename__ = "tickets"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(20), nullable=False, default="medium")
    status = db.Column(db.String(20), nullable=False, default="open")
    created_by = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    assigned_to = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def to_dict(self):
        """Serialize the ticket to a JSON-safe dict."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
            "created_by": self.created_by,
            "assigned_to": self.assigned_to,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f"<Ticket id={self.id} title={self.title!r} status={self.status!r}>"
