# Support Ticket Management API

A clean, modular **REST API** for managing support tickets, built with **Python, Flask, SQLAlchemy, and MySQL**. It supports user registration and login, full ticket lifecycle management (create, read, update, delete), assignment, status changes, and search by status or priority — all with proper input validation and consistent JSON error handling.

No JWT, Docker, or Swagger — just a straightforward, well-organized Flask application that runs after installing the requirements and importing the SQL file.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Database Schema](#database-schema)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Running the App](#running-the-app)
- [API Reference](#api-reference)
- [Response Format](#response-format)
- [Validation Rules](#validation-rules)
- [Postman Collection](#postman-collection)
- [Screenshots](#screenshots)
- [Notes & Future Improvements](#notes--future-improvements)

---

## Features

- **User Registration** — create an account with a name, email, password, and role.
- **User Login** — authenticate with email and password (passwords stored as salted hashes).
- **Create Ticket** — raise a new support ticket.
- **View All Tickets** — list every ticket, with optional filters.
- **View Ticket by ID** — fetch a single ticket.
- **Update Ticket** — edit title, description, priority, status, or assignee.
- **Delete Ticket** — remove a ticket.
- **Assign Ticket** — assign a ticket to a user.
- **Change Ticket Status** — move a ticket through its lifecycle.
- **Search by Status** — filter tickets by status (open, in_progress, resolved, closed).
- **Search by Priority** — filter tickets by priority (low, medium, high, urgent).

---

## Tech Stack

| Layer            | Technology                          |
|------------------|-------------------------------------|
| Language         | Python 3.10+                        |
| Web Framework    | Flask 3                             |
| ORM              | Flask-SQLAlchemy / SQLAlchemy 2     |
| Database         | MySQL 8 (via PyMySQL driver)        |
| Password Hashing | Werkzeug (`pbkdf2:sha256`)          |
| API Style        | REST (JSON over HTTP)               |

---

## Project Structure

```
Support-Ticket-Management-API/
│
├── app.py                   # App factory, blueprint registration, error handlers, entry point
├── config.py                # Configuration (reads env vars, builds the MySQL URI)
├── models.py                # SQLAlchemy models: User and Ticket
├── routes.py                # All REST API endpoints (the Blueprint)
├── requirements.txt         # Python dependencies
├── schema.sql               # MySQL database + tables + sample seed data
├── README.md                # This file
├── .gitignore               # Standard Python ignores
├── screenshots/             # Place API screenshots here
└── postman_collection.json  # Importable Postman collection (all endpoints)
```

---

## Database Schema

### `users`

| Column     | Type         | Notes                                   |
|------------|--------------|-----------------------------------------|
| id         | INT (PK)     | Auto-increment                          |
| name       | VARCHAR(100) | Required                                |
| email      | VARCHAR(120) | Required, unique                        |
| password   | VARCHAR(255) | Stored as a salted hash (never plain)   |
| role       | VARCHAR(20)  | `user` (default), `agent`, or `admin`   |

### `tickets`

| Column      | Type         | Notes                                                   |
|-------------|--------------|---------------------------------------------------------|
| id          | INT (PK)     | Auto-increment                                          |
| title       | VARCHAR(200) | Required                                                |
| description | TEXT         | Required                                                |
| priority    | VARCHAR(20)  | `low`, `medium` (default), `high`, `urgent`             |
| status      | VARCHAR(20)  | `open` (default), `in_progress`, `resolved`, `closed`   |
| created_by  | INT (FK)     | References `users.id` (ON DELETE CASCADE)               |
| assigned_to | INT (FK)     | References `users.id`, nullable (ON DELETE SET NULL)    |
| created_at  | DATETIME     | Defaults to the current timestamp                       |

---

## Getting Started

### Prerequisites

- Python 3.10 or newer
- MySQL 8 (running locally or reachable over the network)
- `pip` and `virtualenv` (recommended)

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/Support-Ticket-Management-API.git
cd Support-Ticket-Management-API
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create the database (import the SQL file)

This creates the `support_ticket_db` database, both tables, and some sample data:

```bash
mysql -u root -p < schema.sql
```

> The seed users all use the password **`Password123`**, so you can log in immediately:
> `alice@example.com` (admin), `bob@example.com` (user), `carol@example.com` (agent).

---

## Configuration

The app reads its database settings from environment variables and falls back to local defaults. You can either export them or create a `.env` file in the project root (it is auto-loaded if `python-dotenv` is installed).

| Variable         | Default              | Description                |
|------------------|----------------------|----------------------------|
| `MYSQL_USER`     | `root`               | MySQL username             |
| `MYSQL_PASSWORD` | `root`               | MySQL password             |
| `MYSQL_HOST`     | `localhost`          | MySQL host                 |
| `MYSQL_PORT`     | `3306`               | MySQL port                 |
| `MYSQL_DB`       | `support_ticket_db`  | Database name              |
| `SECRET_KEY`     | `change-this-...`    | Flask secret key           |

Example `.env`:

```env
MYSQL_USER=root
MYSQL_PASSWORD=yourpassword
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DB=support_ticket_db
```

---

## Running the App

```bash
python app.py
```

The API starts on **http://localhost:5000**. Verify it is up:

```bash
curl http://localhost:5000/api/health
```

```json
{ "success": true, "message": "Support Ticket Management API is running." }
```

---

## API Reference

Base URL: **`http://localhost:5000/api`**

| # | Method | Endpoint                                  | Description                  |
|---|--------|-------------------------------------------|------------------------------|
| 1 | GET    | `/health`                                 | Health check                 |
| 2 | POST   | `/register`                               | Register a new user          |
| 3 | POST   | `/login`                                  | Log in                       |
| 4 | GET    | `/users`                                  | List all users               |
| 5 | GET    | `/users/<id>`                             | Get a user by id             |
| 6 | POST   | `/tickets`                                | Create a ticket              |
| 7 | GET    | `/tickets`                                | List tickets (with filters)  |
| 8 | GET    | `/tickets/<id>`                           | Get a ticket by id           |
| 9 | PUT    | `/tickets/<id>`                           | Update a ticket              |
| 10| DELETE | `/tickets/<id>`                           | Delete a ticket              |
| 11| PUT    | `/tickets/<id>/assign`                    | Assign a ticket to a user    |
| 12| PUT    | `/tickets/<id>/status`                    | Change a ticket's status     |
| 13| GET    | `/tickets/search/status/<status>`         | Search tickets by status     |
| 14| GET    | `/tickets/search/priority/<priority>`     | Search tickets by priority   |

> Tickets can also be filtered through query parameters on `GET /tickets`, and these can be combined:
> `/tickets?status=open`, `/tickets?priority=high`, `/tickets?created_by=2`, `/tickets?assigned_to=3`.

### Example requests & responses

**Register**

```http
POST /api/register
Content-Type: application/json

{
  "name": "David New",
  "email": "david@example.com",
  "password": "Password123",
  "role": "user"
}
```

```json
{
  "success": true,
  "message": "User registered successfully.",
  "data": { "id": 4, "name": "David New", "email": "david@example.com", "role": "user" }
}
```

**Login**

```http
POST /api/login
Content-Type: application/json

{ "email": "bob@example.com", "password": "Password123" }
```

```json
{
  "success": true,
  "message": "Login successful.",
  "data": { "id": 2, "name": "Bob User", "email": "bob@example.com", "role": "user" }
}
```

**Create Ticket**

```http
POST /api/tickets
Content-Type: application/json

{
  "title": "Cannot reset password",
  "description": "The reset email never arrives.",
  "priority": "high",
  "created_by": 2,
  "assigned_to": 3
}
```

```json
{
  "success": true,
  "message": "Ticket created successfully.",
  "data": {
    "id": 5,
    "title": "Cannot reset password",
    "description": "The reset email never arrives.",
    "priority": "high",
    "status": "open",
    "created_by": 2,
    "assigned_to": 3,
    "created_at": "2026-01-15T10:24:00"
  }
}
```

**Assign Ticket**

```http
PUT /api/tickets/5/assign
Content-Type: application/json

{ "assigned_to": 3 }
```

**Change Status**

```http
PUT /api/tickets/5/status
Content-Type: application/json

{ "status": "resolved" }
```

**Search by Priority**

```http
GET /api/tickets/search/priority/urgent
```

---

## Response Format

Every response uses a consistent envelope.

**Success**

```json
{ "success": true, "message": "…", "data": { } }
```

**Error**

```json
{ "success": false, "error": "A user with this email already exists." }
```

### Status codes used

| Code | Meaning                                              |
|------|------------------------------------------------------|
| 200  | OK                                                   |
| 201  | Created (register / create ticket)                  |
| 400  | Bad request (validation failed / invalid JSON)      |
| 401  | Unauthorized (invalid login)                        |
| 404  | Not found (user/ticket/route does not exist)        |
| 405  | Method not allowed                                  |
| 409  | Conflict (duplicate email)                          |
| 500  | Internal server error                               |

---

## Validation Rules

- **name, email, password** are required for registration; email must be valid and unique; password must be at least 6 characters.
- **role** must be one of: `user`, `agent`, `admin`.
- **title, description** are required to create a ticket; `created_by` must reference an existing user.
- **priority** must be one of: `low`, `medium`, `high`, `urgent`.
- **status** must be one of: `open`, `in_progress`, `resolved`, `closed`.
- **assigned_to** must reference an existing user (or `null` to unassign).

---

## Postman Collection

Import **`postman_collection.json`** into Postman:

1. Open Postman → **Import** → select `postman_collection.json`.
2. The collection ships with a `base_url` variable set to `http://localhost:5000/api`.
3. Use the **Authentication** folder to register/login, then the **Tickets** and **Search** folders.

The collection has 18 ready-to-run requests grouped into Health, Authentication, Users, Tickets, and Search.

---

## Screenshots

Add screenshots of your API responses to the `screenshots/` folder and reference them here, for example:

```
![Create Ticket](screenshots/create_ticket.png)
![List Tickets](screenshots/list_tickets.png)
```

---

## Notes & Future Improvements

- Authentication is intentionally simple (no JWT/sessions) per the project scope: login validates credentials and returns the user record. A natural next step is to add token-based auth and protect ticket routes.
- Possible enhancements: pagination and sorting on the ticket list, comments/activity log per ticket, soft deletes, and unit tests with `pytest`.

---

### Author

**Your Name** — built as a portfolio backend project demonstrating Flask, SQLAlchemy, MySQL, and REST API design.
