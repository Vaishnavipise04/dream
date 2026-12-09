"""JSON REST API routes.

Endpoints
---------
GET    /api/inquiries              List inquiries (status + search filters)
POST   /api/inquiries              Create an inquiry
GET    /api/inquiries/summary      Dashboard metrics
PATCH  /api/inquiries/<id>         Update inquiry status
DELETE /api/inquiries/<id>         Delete an inquiry
"""
from flask import Blueprint, jsonify, request

from app.models import ALLOWED_STATUSES
from app.services import inquiry_service as service
from app.utils.validators import is_valid_status

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.get("/inquiries")
def list_inquiries():
    """Return all inquiries, optionally filtered by status and search."""
    status = request.args.get("status", "").strip()
    search = request.args.get("search", "").strip()

    if status and not is_valid_status(status):
        return (
            jsonify(
                {
                    "error": "Invalid status filter.",
                    "allowed_statuses": list(ALLOWED_STATUSES),
                }
            ),
            400,
        )

    inquiries = service.get_inquiries(
        status=status or None, search=search or None
    )
    return jsonify([item.to_dict() for item in inquiries]), 200


@api_bp.post("/inquiries")
def create_inquiry():
    """Create a new inquiry from a JSON body."""
    payload = request.get_json(silent=True)

    if payload is None:
        return jsonify({"error": "Request body must be valid JSON."}), 400
    if not isinstance(payload, dict):
        return jsonify({"error": "JSON body must be an object."}), 400

    try:
        inquiry = service.create_inquiry(payload)
    except service.DuplicateInquiryError as exc:
        return jsonify({"error": exc.message}), 409
    except service.ServiceError as exc:
        return jsonify({"error": exc.message, "errors": exc.errors}), 400

    return jsonify(inquiry.to_dict()), 201


@api_bp.get("/inquiries/summary")
def summary():
    """Return live dashboard metrics."""
    return jsonify(service.get_summary()), 200


@api_bp.patch("/inquiries/<int:inquiry_id>")
def update_inquiry(inquiry_id):
    """Update the status of an inquiry."""
    payload = request.get_json(silent=True)

    if payload is None or not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400
    if "status" not in payload:
        return (
            jsonify({"error": "Field 'status' is required.", "errors": {"status": "Required."}}),
            400,
        )

    try:
        inquiry = service.update_status(inquiry_id, payload.get("status"))
    except service.NotFoundError as exc:
        return jsonify({"error": exc.message}), 404
    except service.ServiceError as exc:
        return jsonify({"error": exc.message, "errors": exc.errors}), 400

    return jsonify(inquiry.to_dict()), 200


@api_bp.delete("/inquiries/<int:inquiry_id>")
def delete_inquiry(inquiry_id):
    """Delete an inquiry by id."""
    try:
        service.delete_inquiry(inquiry_id)
    except service.NotFoundError as exc:
        return jsonify({"error": exc.message}), 404

    return (
        jsonify(
            {
                "message": "Inquiry deleted successfully.",
                "id": inquiry_id,
            }
        ),
        200,
    )
