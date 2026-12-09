# Course Inquiry Tracker

A full-stack **Course Inquiry Tracker** web application built with **Python, Flask, SQLAlchemy, Jinja2 and Bootstrap 5**. It provides a clean admin dashboard for managing student course inquiries and a well-structured **JSON REST API** for programmatic access.

Built for the **Dream Software Development and Research Center, Solapur** as part of the Python Flask Intern 24-Hour Mini Assessment.

---

## Project Overview

Educational institutes receive a large number of course inquiries from prospective students across different channels. Tracking these inquiries manually (in notebooks or spreadsheets) leads to missed follow-ups, duplicate entries and a poor conversion experience.

**Course Inquiry Tracker** centralises everything in a single admin dashboard. Staff can capture an inquiry, track its lifecycle from **New → Contacted → Enrolled → Closed**, search and filter records instantly, and get a real-time snapshot of the admissions pipeline — all backed by a safe, validated database layer and a reusable REST API.

---

## Objectives

- Provide a single, reliable system to record and manage course inquiries.
- Reduce missed follow-ups with clear, trackable inquiry statuses.
- Prevent duplicate inquiries for the same student and course.
- Give administrators instant visibility into the admissions pipeline (total, new, enrolled).
- Enforce consistent validation across the web UI and the API.
- Demonstrate clean Flask architecture: application factory, blueprints, a service layer, shared validators and automated tests.
- Expose the same business logic through a documented JSON REST API for future integrations.

---

## Features

- **Live dashboard statistics** — Total, New and Enrolled counts.
- **Inquiry management** — add, view, edit status and delete inquiries.
- **Status lifecycle** — `New`, `Contacted`, `Enrolled`, `Closed`.
- **Search** by student name or phone number (partial match).
- **Filter** inquiries by status.
- **Duplicate detection** — blocks the same phone + same course when an open inquiry (`New` or `Contacted`) already exists.
- **Server-side validation** with friendly, field-level error messages.
- **Responsive admin UI** built with Bootstrap 5 + Bootstrap Icons.
- **JSON REST API** with correct HTTP status codes (`200`, `201`, `400`, `404`, `405`, `409`).
- **Centralised business logic** in a service layer, shared by web routes and the API.
- **Automated test suite** (33 tests) using `pytest`.
- **CLI helpers** for database initialisation and demo seeding.

---

## Technologies Used

| Layer | Technology |
|---|---|
| Language | Python 3.9+ |
| Web Framework | Flask 3.1 |
| ORM | Flask-SQLAlchemy 3.1 / SQLAlchemy 2.0 |
| Database | SQLite |
| Templating | Jinja2 |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5, Bootstrap Icons |
| Testing | pytest |
| Deployment | Gunicorn (Procfile) / Render |

---

## Project Folder Structure

```text
course-inquiry-tracker/
|-- app/
|   |-- __init__.py              # Application factory, error handlers, CLI commands
|   |-- models.py                # SQLAlchemy models & allowed statuses
|   |-- routes/
|   |   |-- __init__.py
|   |   |-- web_routes.py        # Server-rendered HTML pages
|   |   `-- api_routes.py        # JSON REST API
|   |-- services/
|   |   |-- __init__.py
|   |   `-- inquiry_service.py   # Business logic & duplicate rule
|   |-- utils/
|   |   |-- __init__.py
|   |   `-- validators.py        # Shared validation helpers
|   |-- templates/
|   |   |-- base.html
|   |   |-- dashboard.html
|   |   |-- add_inquiry.html
|   |   |-- edit_inquiry.html
|   |   |-- view_inquiry.html
|   |   `-- error.html
|   `-- static/
|       |-- css/style.css
|       |-- js/script.js
|       `-- images/              # Screenshots / assets
|-- tests/
|   |-- conftest.py
|   |-- test_web.py
|   `-- test_api.py
|-- instance/                    # Local SQLite database (git-ignored)
|-- config.py                    # Configuration (dev & test)
|-- run.py                       # Application entry point
|-- Procfile                     # Gunicorn process definition
|-- requirements.txt
|-- .gitignore
`-- README.md
```

---

## Installation Instructions

### Prerequisites
- Python 3.9 or newer
- pip
- Git

### 1. Clone the repository
```bash
git clone https://github.com/Vaishnavipise04/course-inquiry-tracker.git
cd course-inquiry-tracker
```

### 2. Create and activate a virtual environment

**Windows**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

---

## How to Run the Project

Start the development server:
```bash
python run.py
```

Open your browser at: **http://127.0.0.1:5000**

### Optional: Seed sample data
```bash
flask --app run.py init-db
flask --app run.py seed
```

The database and tables are created automatically on first run. The local SQLite file is stored in `instance/` and is excluded from Git.

### Run the test suite
```bash
python -m pytest -q
```

---

## Screenshots

> Add your own screenshots to `app/static/images/` and reference them below.

| Dashboard | Add Inquiry |
|---|---|
| ![Dashboard](app/static/images/dashboard.png) | ![Add Inquiry](app/static/images/add-inquiry.png) |

| Edit Status | Inquiry Details |
|---|---|
| ![Edit Status](app/static/images/edit-inquiry.png) | ![Inquiry Details](app/static/images/view-inquiry.png) |

Suggested screenshots to capture:
- Admin dashboard with statistics cards and inquiry table
- Add Inquiry form (including validation errors)
- Edit inquiry status page
- Inquiry details view
- JSON API response (`/api/inquiries`)

---

## Database Schema (`inquiries`)

| Column | Type | Notes |
|---|---|---|
| id | Integer, PK | Auto increment |
| student_name | Text | Required |
| phone | Text | Required, exactly 10 digits |
| course_name | Text | Required |
| status | Text | New / Contacted / Enrolled / Closed (default: New) |
| created_at | DateTime | Auto generated |

---

## Validation & Business Rules

- `student_name`, `phone` and `course_name` are required.
- `phone` must be exactly **10 digits**.
- `status` must be one of: `New`, `Contacted`, `Enrolled`, `Closed`.
- Duplicate is blocked when the same `phone` + same `course_name` already has an open inquiry (`New` or `Contacted`).
- All database access uses the SQLAlchemy ORM (parameterised / safe queries).

---

## Web Routes

| Method | Route | Description |
|---|---|---|
| GET | `/` | Dashboard (statistics + table + search / filter) |
| GET | `/inquiries` | Full inquiry list view |
| GET / POST | `/inquiries/add` | Add a new inquiry |
| GET | `/inquiries/<id>` | View a single inquiry |
| GET / POST | `/inquiries/<id>/edit` | Update inquiry status |
| POST | `/inquiries/<id>/delete` | Delete an inquiry |

---

## REST API

Base URL: `http://127.0.0.1:5000`

### List inquiries
```bash
curl http://127.0.0.1:5000/api/inquiries
curl "http://127.0.0.1:5000/api/inquiries?status=New&search=98765"
```

### Create inquiry
```bash
curl -X POST http://127.0.0.1:5000/api/inquiries ^
  -H "Content-Type: application/json" ^
  -d "{\"student_name\":\"Vaishnavi Pise\",\"phone\":\"9876543210\",\"course_name\":\"Python Full Stack\"}"
```

### Update status
```bash
curl -X PATCH http://127.0.0.1:5000/api/inquiries/1 ^
  -H "Content-Type: application/json" ^
  -d "{\"status\":\"Contacted\"}"
```

### Delete inquiry
```bash
curl -X DELETE http://127.0.0.1:5000/api/inquiries/1
```

### Summary
```bash
curl http://127.0.0.1:5000/api/inquiries/summary
```

Example summary response:
```json
{
  "total": 12,
  "new": 5,
  "enrolled": 3
}
```

### API Status Codes

| Code | Meaning |
|---|---|
| `200 OK` | Successful GET / PATCH / DELETE |
| `201 Created` | Inquiry created |
| `400 Bad Request` | Validation / invalid JSON / invalid status filter |
| `404 Not Found` | Inquiry not found |
| `405 Method Not Allowed` | Wrong HTTP method |
| `409 Conflict` | Duplicate open inquiry |

---

## Deployment (Render)

- **Build command:** `pip install -r requirements.txt`
- **Start command:** `gunicorn run:app`
- **Environment variable:** `SECRET_KEY=<strong-random-value>`

> Note: SQLite on free hosting tiers may reset on redeploy. Use a persistent disk or a managed database (e.g. PostgreSQL) for production.

---

## Future Scope

- **Authentication & roles** — admin login with role-based access control.
- **Follow-up reminders** — scheduled notifications and next-action dates for open inquiries.
- **Notes & activity history** — per-inquiry comments and a full audit trail of status changes.
- **Advanced analytics** — charts for conversion rates, enquiries over time and course popularity.
- **Pagination & bulk actions** — handle large datasets efficiently.
- **Export / import** — CSV and Excel export of inquiry data.
- **Email / SMS integration** — automated acknowledgment and follow-up messages.
- **Managed production database** — PostgreSQL / MySQL with migrations (Alembic).
- **API authentication** — token-based access and rate limiting.
- **PWA / mobile-friendly enhancements** for on-the-go admissions teams.

---

## Author

**Vaishnavi Pise**
Dream Software Development and Research Center, Solapur
Python Flask Intern — 24-Hour Mini Assessment

GitHub: [@Vaishnavipise04](https://github.com/Vaishnavipise04)
