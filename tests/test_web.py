"""Automated tests for the server-rendered web interface."""


def _create(app, name="Vaishnavi Pise", phone="9876543210", course="Python Full Stack"):
    """Create an inquiry directly through the service layer."""
    from app.services import inquiry_service as service

    with app.app_context():
        inquiry = service.create_inquiry(
            {"student_name": name, "phone": phone, "course_name": course}
        )
        return inquiry.id


def test_dashboard_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Total Inquiries" in html
    assert "New Inquiries" in html
    assert "Enrolled Inquiries" in html


def test_add_inquiry_success(client):
    response = client.post(
        "/inquiries/add",
        data={
            "student_name": "Vaishnavi Pise",
            "phone": "9876543210",
            "course_name": "Python Full Stack",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "added successfully" in html
    assert "Vaishnavi Pise" in html


def test_add_inquiry_empty_name(client):
    response = client.post(
        "/inquiries/add",
        data={"student_name": "", "phone": "9876543210", "course_name": "Python"},
    )
    assert response.status_code == 400
    assert "Student name is required." in response.get_data(as_text=True)


def test_add_inquiry_invalid_phone(client):
    response = client.post(
        "/inquiries/add",
        data={"student_name": "Rohit", "phone": "123", "course_name": "Python"},
    )
    assert response.status_code == 400
    assert "exactly 10 digits" in response.get_data(as_text=True)


def test_add_inquiry_invalid_course(client):
    response = client.post(
        "/inquiries/add",
        data={"student_name": "Rohit", "phone": "9876543210", "course_name": ""},
    )
    assert response.status_code == 400
    assert "Course name is required." in response.get_data(as_text=True)


def test_add_duplicate_inquiry(client):
    payload = {
        "student_name": "Vaishnavi Pise",
        "phone": "9876543210",
        "course_name": "Python Full Stack",
    }
    client.post("/inquiries/add", data=payload)
    response = client.post("/inquiries/add", data=payload)
    assert response.status_code == 409
    assert (
        "This student already has an open inquiry for this course."
        in response.get_data(as_text=True)
    )


def test_update_status(app, client):
    inquiry_id = _create(app)

    response = client.post(
        f"/inquiries/{inquiry_id}/edit",
        data={"status": "Enrolled"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "Inquiry status updated successfully." in response.get_data(as_text=True)

    from app.services import inquiry_service as service

    with app.app_context():
        assert service.get_inquiry(inquiry_id).status == "Enrolled"


def test_update_invalid_status(app, client):
    inquiry_id = _create(app)
    response = client.post(
        f"/inquiries/{inquiry_id}/edit", data={"status": "Pending"}
    )
    assert response.status_code == 400
    assert "Invalid status" in response.get_data(as_text=True)


def test_delete_inquiry(app, client):
    inquiry_id = _create(app)
    response = client.post(
        f"/inquiries/{inquiry_id}/delete", follow_redirects=True
    )
    assert response.status_code == 200
    assert "Inquiry deleted successfully." in response.get_data(as_text=True)

    from app.services import inquiry_service as service

    with app.app_context():
        assert service.get_inquiry_or_none(inquiry_id) is None


def test_search_by_name(app, client):
    _create(app, name="Alice Sharma", phone="9000000001", course="Python")
    _create(app, name="Bob Verma", phone="9000000002", course="Java")

    html = client.get("/?search=Alice").get_data(as_text=True)
    assert "Alice Sharma" in html
    assert "Bob Verma" not in html


def test_search_by_phone(app, client):
    _create(app, name="Alice Sharma", phone="9000000001", course="Python")
    _create(app, name="Bob Verma", phone="9000000002", course="Java")

    html = client.get("/?search=0002").get_data(as_text=True)
    assert "Bob Verma" in html
    assert "Alice Sharma" not in html


def test_filter_by_status(app, client):
    first_id = _create(app, name="Alice Sharma", phone="9000000001", course="Python")
    _create(app, name="Bob Verma", phone="9000000002", course="Java")

    from app.services import inquiry_service as service

    with app.app_context():
        service.update_status(first_id, "Enrolled")

    html = client.get("/?status=Enrolled").get_data(as_text=True)
    assert "Alice Sharma" in html
    assert "Bob Verma" not in html


def test_dashboard_statistics(app, client):
    _create(app, name="Alice Sharma", phone="9000000001", course="Python")
    second_id = _create(app, name="Bob Verma", phone="9000000002", course="Java")

    from app.services import inquiry_service as service

    with app.app_context():
        service.update_status(second_id, "Enrolled")

    html = client.get("/").get_data(as_text=True)
    assert 'class="stat-value">2</span>' in html  # total
    assert 'class="stat-value">1</span>' in html  # new
    assert 'class="stat-value">1</span>' in html  # enrolled


def test_view_inquiry(app, client):
    inquiry_id = _create(app)
    response = client.get(f"/inquiries/{inquiry_id}")
    assert response.status_code == 200
    assert "Vaishnavi Pise" in response.get_data(as_text=True)


def test_view_missing_inquiry(client):
    response = client.get("/inquiries/9999")
    assert response.status_code == 404
