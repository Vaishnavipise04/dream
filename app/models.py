"""SQLAlchemy models for the Course Inquiry Tracker."""
from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# The four statuses allowed by the assessment specification.
ALLOWED_STATUSES = ("New", "Contacted", "Enrolled", "Closed")


class Inquiry(db.Model):
    """A single course inquiry submitted by a prospective student."""

    __tablename__ = "inquiries"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(10), nullable=False)
    course_name = db.Column(db.String(120), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="New")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    def to_dict(self):
        """Serialize the model to a JSON-friendly dictionary."""
        return {
            "id": self.id,
            "student_name": self.student_name,
            "phone": self.phone,
            "course_name": self.course_name,
            "status": self.status,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S")
            if self.created_at
            else None,
        }

    def __repr__(self):
        return f"<Inquiry {self.id}: {self.student_name} - {self.course_name}>"
