# Mini Course Inquiry Tracker

A full-stack Course Inquiry Tracker built with Python Flask, SQLite, SQLAlchemy, Jinja2, and Bootstrap 5. It provides an admin dashboard for managing course inquiries and a JSON REST API.

Built for the **Dream Software Development and Research Center, Solapur** - Python Flask Intern 24-Hour Mini Assessment.

## Features

- Dashboard with live **Total / New / Enrolled** statistics
- Inquiry table with ID, student, phone, course, status, created date, and actions
- Add inquiry form with server-side validation and friendly errors
- Edit inquiry status (New, Contacted, Enrolled, Closed)
- Delete inquiry with confirmation
- Search by student name or phone (partial match)
- Filter by status
- Duplicate rule: blocks same phone + same course when an open inquiry (`New` or `Contacted`) exists
- Responsive admin UI (Bootstrap 5)
- JSON REST API with proper status codes (`200`, `201`, `400`, `404`, `405`, `409`)
- Automated tests (pytest)

## Tech Stack

- **Backend:** Python 3.9+, Flask 3.1
- **ORM:** Flask-SQLAlchemy / SQLAlchemy
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript, Bootstrap 5, Jinja2
- **Testing:** pytest

## Project Structure

```text
dream-course-inquiry-tracker/
|-- app/
|   |-- __init__.py
|   |-- models.py
|   |-- routes/
|   |   |-- __init__.py
|   |   |-- web_routes.py
|   |   `-- api_routes.py
|   |-- services/
|   |   |-- __init__.py
|   |   `-- inquiry_service.py
|   |-- utils/
|   |   |-- __init__.py
|   |   `-- validators.py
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
|       `-- images/.gitkeep
|-- tests/
|   |-- conftest.py
|   |-- test_web.py
|   `-- test_api.py
|-- instance/
|-- config.py
|-- run.py
|-- requirements.txt
|-- .gitignore
`-- README.md
```

## Setup (Windows)

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Open: http://127.0.0.1:5000

### Optional CLI

```bash
flask --app run.py init-db
flask --app run.py seed
```

## Database Schema (`inquiries`)

| Column | Type | Notes |
|---|---|---|
| id | Integer, PK | Auto increment |
| student_name | Text | Required |
| phone | Text | Required, exactly 10 digits |
| course_name | Text | Required |
| status | Text | New / Contacted / Enrolled / Closed (default: New) |
| created_at | DateTime | Auto generated |

## Validation & Business Rules

- `student_name`, `phone`, and `course_name` are required.
- `phone` must be exactly 10 digits.
- `status` must be one of: `New`, `Contacted`, `Enrolled`, `Closed`.
- Duplicate is blocked when the same `phone` + same `course_name` already has an open inquiry (`New` or `Contacted`).
- All DB access uses SQLAlchemy ORM (parameterized/safe queries).

## Web Routes

- `GET /` - Dashboard (summary + table + search/filter)
- `GET /inquiries` - Inquiry list view
- `GET/POST /inquiries/add` - Add inquiry
- `GET /inquiries/<id>` - View inquiry
- `GET/POST /inquiries/<id>/edit` - Update status
- `POST /inquiries/<id>/delete` - Delete inquiry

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

- `200 OK` - successful GET/PATCH/DELETE
- `201 Created` - inquiry created
- `400 Bad Request` - validation/invalid JSON/invalid status filter
- `404 Not Found` - inquiry not found
- `405 Method Not Allowed` - wrong method
- `409 Conflict` - duplicate open inquiry

## Testing

```bash
venv\Scripts\activate
python -m pytest -q
```

## Deployment (Render)

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn run:app`
- Add env var: `SECRET_KEY=<strong-random-value>`

Note: SQLite on free hosting may reset on redeploy; use a persistent disk or managed DB for production.

## GitHub Submission Checklist

- [x] `requirements.txt`
- [x] `.gitignore` (excludes `venv/`, `__pycache__/`, local db files)
- [x] README with setup + API curl examples
- [x] Meaningful commit history (3+ commits)

Suggested commit sequence:
1. `chore: initialize flask project structure`
2. `feat: add inquiry model, validation, and dashboard CRUD`
3. `feat: add JSON API, duplicate rule, and tests`
4. `docs: add README and deployment notes`

## Author

Dream Software Development and Research Center, Solapur  
Python Flask Intern - 24-Hour Mini Assessment
