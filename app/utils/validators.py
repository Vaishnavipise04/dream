"""Reusable validation helpers.

All validation lives here so that both the web form routes and the JSON
API share exactly the same rules.
"""
import re

from app.models import ALLOWED_STATUSES

PHONE_PATTERN = re.compile(r"^\d{10}$")
MAX_NAME_LENGTH = 120
MAX_COURSE_LENGTH = 120


def clean_text(value):
    """Normalise an arbitrary value into a trimmed string."""
    if value is None:
        return ""
    return str(value).strip()


def is_valid_phone(phone):
    """Return True when the phone number is exactly 10 digits."""
    return bool(PHONE_PATTERN.match(clean_text(phone)))


def is_valid_status(status):
    """Return True when the status is one of the allowed values."""
    return clean_text(status) in ALLOWED_STATUSES


def validate_inquiry_payload(data):
    """Validate an inquiry payload.

    ``data`` may be a dict, a Flask ``request.form`` MultiDict or any object
    exposing ``.get``. Returns a tuple ``(cleaned_data, errors)``.
    """
    errors = {}

    student_name = clean_text(data.get("student_name"))
    phone = clean_text(data.get("phone"))
    course_name = clean_text(data.get("course_name"))

    if not student_name:
        errors["student_name"] = "Student name is required."
    elif len(student_name) > MAX_NAME_LENGTH:
        errors["student_name"] = (
            f"Student name cannot exceed {MAX_NAME_LENGTH} characters."
        )

    if not phone:
        errors["phone"] = "Phone number is required."
    elif not PHONE_PATTERN.match(phone):
        errors["phone"] = "Phone number must contain exactly 10 digits."

    if not course_name:
        errors["course_name"] = "Course name is required."
    elif len(course_name) > MAX_COURSE_LENGTH:
        errors["course_name"] = (
            f"Course name cannot exceed {MAX_COURSE_LENGTH} characters."
        )

    cleaned = {
        "student_name": student_name,
        "phone": phone,
        "course_name": course_name,
    }
    return cleaned, errors


def validate_status(status):
    """Return an error message for an invalid status, else ``None``."""
    if not is_valid_status(status):
        allowed = ", ".join(ALLOWED_STATUSES)
        return f"Invalid status. Allowed values are: {allowed}."
    return None
