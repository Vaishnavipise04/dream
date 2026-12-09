"""Business logic for inquiries.

Routes stay thin and delegate all database work and the duplicate-check
rule to this module. This keeps the code reusable and easy to test.
"""
from sqlalchemy import or_

from app.models import Inquiry, db
from app.utils.validators import (
    clean_text,
    is_valid_status,
    validate_inquiry_payload,
)

# Existing inquiries in these statuses count as an "open" inquiry.
OPEN_STATUSES = ("New", "Contacted")

DUPLICATE_MESSAGE = "This student already has an open inquiry for this course."


class ServiceError(Exception):
    """Base error carrying an HTTP status code and field-level errors."""

    status_code = 400

    def __init__(self, message, errors=None, status_code=None):
        super().__init__(message)
        self.message = message
        self.errors = errors or {}
        if status_code is not None:
            self.status_code = status_code


class DuplicateInquiryError(ServiceError):
    """Raised when an open duplicate inquiry already exists."""

    def __init__(self, message=DUPLICATE_MESSAGE):
        super().__init__(message, status_code=409)


class NotFoundError(ServiceError):
    """Raised when an inquiry with the requested id does not exist."""

    def __init__(self, inquiry_id):
        super().__init__(
            f"Inquiry with id {inquiry_id} was not found.", status_code=404
        )
        self.inquiry_id = inquiry_id


def _has_open_duplicate(phone, course_name):
    """Check for an existing New/Contacted inquiry with the same key."""
    return (
        Inquiry.query.filter(
            Inquiry.phone == phone,
            Inquiry.course_name == course_name,
            Inquiry.status.in_(OPEN_STATUSES),
        ).first()
        is not None
    )


def get_inquiries(status=None, search=None):
    """Return inquiries, optionally filtered by status and/or search text.

    Search matches the student's name or phone number (partial match).
    """
    query = Inquiry.query

    status = clean_text(status)
    if status and is_valid_status(status):
        query = query.filter(Inquiry.status == status)

    search = clean_text(search)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Inquiry.student_name.ilike(pattern),
                Inquiry.phone.ilike(pattern),
            )
        )

    return query.order_by(Inquiry.id.desc()).all()


def get_inquiry_or_none(inquiry_id):
    """Return a single inquiry or ``None`` when it does not exist."""
    return db.session.get(Inquiry, inquiry_id)


def get_inquiry(inquiry_id):
    """Return a single inquiry or raise :class:`NotFoundError`."""
    inquiry = get_inquiry_or_none(inquiry_id)
    if inquiry is None:
        raise NotFoundError(inquiry_id)
    return inquiry


def create_inquiry(data):
    """Validate, check duplicates and persist a new inquiry."""
    cleaned, errors = validate_inquiry_payload(data)
    if errors:
        raise ServiceError("Please correct the highlighted fields.", errors)

    status = clean_text(data.get("status")) or "New"
    if not is_valid_status(status):
        raise ServiceError(
            "Invalid status.",
            {"status": "Status must be New, Contacted, Enrolled or Closed."},
        )

    if _has_open_duplicate(cleaned["phone"], cleaned["course_name"]):
        raise DuplicateInquiryError()

    inquiry = Inquiry(
        student_name=cleaned["student_name"],
        phone=cleaned["phone"],
        course_name=cleaned["course_name"],
        status=status,
    )

    try:
        db.session.add(inquiry)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return inquiry


def update_status(inquiry_id, status):
    """Update only the status of an existing inquiry."""
    status = clean_text(status)
    if not is_valid_status(status):
        raise ServiceError(
            "Invalid status.",
            {"status": "Status must be New, Contacted, Enrolled or Closed."},
        )

    inquiry = get_inquiry(inquiry_id)
    inquiry.status = status

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return inquiry


def delete_inquiry(inquiry_id):
    """Delete an inquiry by id. Raises :class:`NotFoundError` if missing."""
    inquiry = get_inquiry(inquiry_id)

    try:
        db.session.delete(inquiry)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return inquiry


def get_summary():
    """Return the live dashboard metrics: total, new and enrolled counts."""
    total = db.session.query(Inquiry).count()
    new = db.session.query(Inquiry).filter(Inquiry.status == "New").count()
    enrolled = db.session.query(Inquiry).filter(Inquiry.status == "Enrolled").count()
    return {"total": total, "new": new, "enrolled": enrolled}
