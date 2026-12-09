"""Server-rendered web routes (HTML pages)."""
from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from app.models import ALLOWED_STATUSES
from app.services import inquiry_service as service

web_bp = Blueprint("web", __name__)


def _render_dashboard(section):
    status = request.args.get("status", "").strip()
    search = request.args.get("search", "").strip()

    filter_status = status if status in ALLOWED_STATUSES else None
    inquiries = service.get_inquiries(status=filter_status, search=search)
    summary = service.get_summary()

    return render_template(
        "dashboard.html",
        section=section,
        inquiries=inquiries,
        summary=summary,
        statuses=ALLOWED_STATUSES,
        active_status=status,
        search=search,
    )


@web_bp.route("/")
def dashboard():
    """Main dashboard with statistics, search, filter and inquiry table."""
    return _render_dashboard(section="dashboard")


@web_bp.route("/inquiries")
def inquiries():
    """Focused list view of all inquiries."""
    return _render_dashboard(section="inquiries")


@web_bp.route("/inquiries/add", methods=["GET", "POST"])
def add_inquiry():
    """Show and process the 'add inquiry' form."""
    if request.method == "POST":
        form = request.form.to_dict()
        try:
            inquiry = service.create_inquiry(form)
        except service.DuplicateInquiryError as exc:
            flash(exc.message, "danger")
            return render_template(
                "add_inquiry.html",
                form=form,
                errors={},
                statuses=ALLOWED_STATUSES,
            ), 409
        except service.ServiceError as exc:
            flash(exc.message, "danger")
            return render_template(
                "add_inquiry.html",
                form=form,
                errors=exc.errors,
                statuses=ALLOWED_STATUSES,
            ), 400

        flash(
            f"Inquiry for {inquiry.student_name} was added successfully.",
            "success",
        )
        return redirect(url_for("web.dashboard"))

    return render_template(
        "add_inquiry.html",
        form={},
        errors={},
        statuses=ALLOWED_STATUSES,
    )


@web_bp.route("/inquiries/<int:inquiry_id>")
def view_inquiry(inquiry_id):
    """Show the full details of a single inquiry."""
    try:
        inquiry = service.get_inquiry(inquiry_id)
    except service.NotFoundError:
        abort(404)
    return render_template("view_inquiry.html", inquiry=inquiry)


@web_bp.route("/inquiries/<int:inquiry_id>/edit", methods=["GET", "POST"])
def edit_inquiry(inquiry_id):
    """Edit the status of an inquiry."""
    try:
        inquiry = service.get_inquiry(inquiry_id)
    except service.NotFoundError:
        abort(404)

    if request.method == "POST":
        new_status = request.form.get("status")
        try:
            service.update_status(inquiry_id, new_status)
        except service.NotFoundError:
            abort(404)
        except service.ServiceError as exc:
            flash(exc.message, "danger")
            return render_template(
                "edit_inquiry.html",
                inquiry=inquiry,
                statuses=ALLOWED_STATUSES,
                errors=exc.errors,
            ), 400

        flash("Inquiry status updated successfully.", "success")
        return redirect(url_for("web.dashboard"))

    return render_template(
        "edit_inquiry.html",
        inquiry=inquiry,
        statuses=ALLOWED_STATUSES,
        errors={},
    )


@web_bp.route("/inquiries/<int:inquiry_id>/delete", methods=["POST"])
def delete_inquiry(inquiry_id):
    """Delete an inquiry (submitted from a confirmation dialog)."""
    try:
        service.delete_inquiry(inquiry_id)
        flash("Inquiry deleted successfully.", "success")
    except service.NotFoundError:
        flash("That inquiry no longer exists.", "danger")

    return redirect(url_for("web.dashboard"))
