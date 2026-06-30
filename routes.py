"""
REST API routes for the Support Ticket Management API.

All routes are registered on a Flask Blueprint named `api` and mounted under
the `/api` prefix in app.py. Responses follow a consistent envelope:

    Success: {"success": true, "message": "...", "data": {...}}
    Error:   {"success": false, "error": "..."}
"""
import re

from flask import Blueprint, jsonify, request

from models import Ticket, User, db

api = Blueprint("api", __name__)

# --- Validation constants ---
ALLOWED_ROLES = {"user", "agent", "admin"}
ALLOWED_PRIORITIES = {"low", "medium", "high", "urgent"}
ALLOWED_STATUSES = {"open", "in_progress", "resolved", "closed"}
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
MIN_PASSWORD_LENGTH = 6


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def success(data=None, message=None, status=200):
    """Build a standard success JSON response."""
    payload = {"success": True}
    if message is not None:
        payload["message"] = message
    if data is not None:
        payload["data"] = data
    return jsonify(payload), status


def error(message, status):
    """Build a standard error JSON response."""
    return jsonify({"success": False, "error": message}), status


def get_body():
    """Return the parsed JSON body, or None if it is missing/invalid."""
    return request.get_json(force=True, silent=True)


def to_int(value):
    """Coerce a value to int, returning None if it cannot be converted."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@api.route("/health", methods=["GET"])
def health():
    """Simple liveness check."""
    return success(message="Support Ticket Management API is running.", status=200)


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
@api.route("/register", methods=["POST"])
def register():
    """Register a new user."""
    data = get_body()
    if data is None:
        return error("Request body must be valid JSON.", 400)

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    role = str(data.get("role", "user")).strip().lower()

    if not name or not email or not password:
        return error("Fields 'name', 'email' and 'password' are required.", 400)
    if not EMAIL_RE.match(email):
        return error("Invalid email format.", 400)
    if len(password) < MIN_PASSWORD_LENGTH:
        return error(
            f"Password must be at least {MIN_PASSWORD_LENGTH} characters long.", 400
        )
    if role not in ALLOWED_ROLES:
        return error(
            f"Invalid role. Allowed values: {', '.join(sorted(ALLOWED_ROLES))}.", 400
        )
    if User.query.filter_by(email=email).first():
        return error("A user with this email already exists.", 409)

    user = User(name=name, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return success(data=user.to_dict(), message="User registered successfully.", status=201)


@api.route("/login", methods=["POST"])
def login():
    """Authenticate a user by email and password."""
    data = get_body()
    if data is None:
        return error("Request body must be valid JSON.", 400)

    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email or not password:
        return error("Fields 'email' and 'password' are required.", 400)

    user = User.query.filter_by(email=email).first()
    if user is None or not user.check_password(password):
        return error("Invalid email or password.", 401)

    return success(data=user.to_dict(), message="Login successful.", status=200)


# ---------------------------------------------------------------------------
# Users (helper endpoints, useful for assigning tickets)
# ---------------------------------------------------------------------------
@api.route("/users", methods=["GET"])
def list_users():
    """List all registered users."""
    users = User.query.order_by(User.id.asc()).all()
    return success(
        data=[u.to_dict() for u in users],
        message=f"{len(users)} user(s) found.",
    )


@api.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    """Fetch a single user by id."""
    user = User.query.get(user_id)
    if user is None:
        return error(f"User with id {user_id} not found.", 404)
    return success(data=user.to_dict())


# ---------------------------------------------------------------------------
# Tickets
# ---------------------------------------------------------------------------
@api.route("/tickets", methods=["POST"])
def create_ticket():
    """Create a new support ticket."""
    data = get_body()
    if data is None:
        return error("Request body must be valid JSON.", 400)

    title = str(data.get("title", "")).strip()
    description = str(data.get("description", "")).strip()
    priority = str(data.get("priority", "medium")).strip().lower()
    status = str(data.get("status", "open")).strip().lower()
    created_by = to_int(data.get("created_by"))
    assigned_to_raw = data.get("assigned_to")

    if not title or not description:
        return error("Fields 'title' and 'description' are required.", 400)
    if priority not in ALLOWED_PRIORITIES:
        return error(
            f"Invalid priority. Allowed values: {', '.join(sorted(ALLOWED_PRIORITIES))}.",
            400,
        )
    if status not in ALLOWED_STATUSES:
        return error(
            f"Invalid status. Allowed values: {', '.join(sorted(ALLOWED_STATUSES))}.",
            400,
        )
    if created_by is None:
        return error("Field 'created_by' (a valid user id) is required.", 400)
    if User.query.get(created_by) is None:
        return error(f"Creator user with id {created_by} not found.", 404)

    assigned_to = None
    if assigned_to_raw is not None:
        assigned_to = to_int(assigned_to_raw)
        if assigned_to is None:
            return error("Field 'assigned_to' must be a valid user id.", 400)
        if User.query.get(assigned_to) is None:
            return error(f"Assignee user with id {assigned_to} not found.", 404)

    ticket = Ticket(
        title=title,
        description=description,
        priority=priority,
        status=status,
        created_by=created_by,
        assigned_to=assigned_to,
    )
    db.session.add(ticket)
    db.session.commit()
    return success(data=ticket.to_dict(), message="Ticket created successfully.", status=201)


@api.route("/tickets", methods=["GET"])
def list_tickets():
    """
    List all tickets.

    Supports optional query filters that can be combined:
      ?status=open
      ?priority=high
      ?created_by=1
      ?assigned_to=2
    """
    query = Ticket.query

    status = request.args.get("status")
    if status:
        status = status.strip().lower()
        if status not in ALLOWED_STATUSES:
            return error(
                f"Invalid status. Allowed values: {', '.join(sorted(ALLOWED_STATUSES))}.",
                400,
            )
        query = query.filter(Ticket.status == status)

    priority = request.args.get("priority")
    if priority:
        priority = priority.strip().lower()
        if priority not in ALLOWED_PRIORITIES:
            return error(
                f"Invalid priority. Allowed values: {', '.join(sorted(ALLOWED_PRIORITIES))}.",
                400,
            )
        query = query.filter(Ticket.priority == priority)

    created_by = request.args.get("created_by")
    if created_by:
        cid = to_int(created_by)
        if cid is None:
            return error("Query parameter 'created_by' must be an integer.", 400)
        query = query.filter(Ticket.created_by == cid)

    assigned_to = request.args.get("assigned_to")
    if assigned_to:
        aid = to_int(assigned_to)
        if aid is None:
            return error("Query parameter 'assigned_to' must be an integer.", 400)
        query = query.filter(Ticket.assigned_to == aid)

    tickets = query.order_by(Ticket.created_at.desc(), Ticket.id.desc()).all()
    return success(
        data=[t.to_dict() for t in tickets],
        message=f"{len(tickets)} ticket(s) found.",
    )


@api.route("/tickets/<int:ticket_id>", methods=["GET"])
def get_ticket(ticket_id):
    """Fetch a single ticket by id."""
    ticket = Ticket.query.get(ticket_id)
    if ticket is None:
        return error(f"Ticket with id {ticket_id} not found.", 404)
    return success(data=ticket.to_dict())


@api.route("/tickets/<int:ticket_id>", methods=["PUT"])
def update_ticket(ticket_id):
    """
    Update one or more fields of a ticket.

    Any subset of these fields may be provided:
      title, description, priority, status, assigned_to
    Pass "assigned_to": null to unassign a ticket.
    """
    ticket = Ticket.query.get(ticket_id)
    if ticket is None:
        return error(f"Ticket with id {ticket_id} not found.", 404)

    data = get_body()
    if data is None:
        return error("Request body must be valid JSON.", 400)
    if not data:
        return error("No fields provided to update.", 400)

    if "title" in data:
        title = str(data.get("title", "")).strip()
        if not title:
            return error("Field 'title' cannot be empty.", 400)
        ticket.title = title

    if "description" in data:
        description = str(data.get("description", "")).strip()
        if not description:
            return error("Field 'description' cannot be empty.", 400)
        ticket.description = description

    if "priority" in data:
        priority = str(data.get("priority", "")).strip().lower()
        if priority not in ALLOWED_PRIORITIES:
            return error(
                f"Invalid priority. Allowed values: {', '.join(sorted(ALLOWED_PRIORITIES))}.",
                400,
            )
        ticket.priority = priority

    if "status" in data:
        status = str(data.get("status", "")).strip().lower()
        if status not in ALLOWED_STATUSES:
            return error(
                f"Invalid status. Allowed values: {', '.join(sorted(ALLOWED_STATUSES))}.",
                400,
            )
        ticket.status = status

    if "assigned_to" in data:
        assigned_to_raw = data.get("assigned_to")
        if assigned_to_raw is None:
            ticket.assigned_to = None
        else:
            assigned_to = to_int(assigned_to_raw)
            if assigned_to is None:
                return error("Field 'assigned_to' must be a valid user id or null.", 400)
            if User.query.get(assigned_to) is None:
                return error(f"Assignee user with id {assigned_to} not found.", 404)
            ticket.assigned_to = assigned_to

    db.session.commit()
    return success(data=ticket.to_dict(), message="Ticket updated successfully.")


@api.route("/tickets/<int:ticket_id>", methods=["DELETE"])
def delete_ticket(ticket_id):
    """Delete a ticket by id."""
    ticket = Ticket.query.get(ticket_id)
    if ticket is None:
        return error(f"Ticket with id {ticket_id} not found.", 404)
    db.session.delete(ticket)
    db.session.commit()
    return success(message=f"Ticket {ticket_id} deleted successfully.")


@api.route("/tickets/<int:ticket_id>/assign", methods=["PUT"])
def assign_ticket(ticket_id):
    """Assign a ticket to a user."""
    ticket = Ticket.query.get(ticket_id)
    if ticket is None:
        return error(f"Ticket with id {ticket_id} not found.", 404)

    data = get_body()
    if data is None:
        return error("Request body must be valid JSON.", 400)

    assigned_to = to_int(data.get("assigned_to"))
    if assigned_to is None:
        return error("Field 'assigned_to' (a valid user id) is required.", 400)

    assignee = User.query.get(assigned_to)
    if assignee is None:
        return error(f"Assignee user with id {assigned_to} not found.", 404)

    ticket.assigned_to = assigned_to
    db.session.commit()
    return success(
        data=ticket.to_dict(),
        message=f"Ticket {ticket_id} assigned to {assignee.name} (user {assignee.id}).",
    )


@api.route("/tickets/<int:ticket_id>/status", methods=["PUT"])
def change_status(ticket_id):
    """Change the status of a ticket."""
    ticket = Ticket.query.get(ticket_id)
    if ticket is None:
        return error(f"Ticket with id {ticket_id} not found.", 404)

    data = get_body()
    if data is None:
        return error("Request body must be valid JSON.", 400)

    status = str(data.get("status", "")).strip().lower()
    if status not in ALLOWED_STATUSES:
        return error(
            f"Invalid status. Allowed values: {', '.join(sorted(ALLOWED_STATUSES))}.",
            400,
        )

    ticket.status = status
    db.session.commit()
    return success(
        data=ticket.to_dict(),
        message=f"Ticket {ticket_id} status changed to '{status}'.",
    )


# ---------------------------------------------------------------------------
# Dedicated search endpoints (path-based)
# ---------------------------------------------------------------------------
@api.route("/tickets/search/status/<status>", methods=["GET"])
def search_by_status(status):
    """Search tickets by status using a path parameter."""
    status = status.strip().lower()
    if status not in ALLOWED_STATUSES:
        return error(
            f"Invalid status. Allowed values: {', '.join(sorted(ALLOWED_STATUSES))}.",
            400,
        )
    tickets = Ticket.query.filter(Ticket.status == status).order_by(Ticket.id.desc()).all()
    return success(
        data=[t.to_dict() for t in tickets],
        message=f"{len(tickets)} ticket(s) with status '{status}'.",
    )


@api.route("/tickets/search/priority/<priority>", methods=["GET"])
def search_by_priority(priority):
    """Search tickets by priority using a path parameter."""
    priority = priority.strip().lower()
    if priority not in ALLOWED_PRIORITIES:
        return error(
            f"Invalid priority. Allowed values: {', '.join(sorted(ALLOWED_PRIORITIES))}.",
            400,
        )
    tickets = (
        Ticket.query.filter(Ticket.priority == priority).order_by(Ticket.id.desc()).all()
    )
    return success(
        data=[t.to_dict() for t in tickets],
        message=f"{len(tickets)} ticket(s) with priority '{priority}'.",
    )
