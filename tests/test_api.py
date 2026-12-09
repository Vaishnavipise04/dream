"""Automated tests for the JSON REST API."""


def create_inquiry(client, name="Vaishnavi Pise", phone="9876543210", course="Python Full Stack"):
    """Helper to create an inquiry through the API."""
    return client.post(
        "/api/inquiries",
        json={"student_name": name, "phone": phone, "course_name": course},
    )


def test_get_inquiries_empty(client):
    response = client.get("/api/inquiries")
    assert response.status_code == 200
    assert response.get_json() == []


def test_create_inquiry_success(client):
    response = create_inquiry(client)
    assert response.status_code == 201
    data = response.get_json()
    assert data["id"] == 1
    assert data["student_name"] == "Vaishnavi Pise"
    assert data["phone"] == "9876543210"
    assert data["course_name"] == "Python Full Stack"
    assert data["status"] == "New"
    assert data["created_at"] is not None


def test_create_inquiry_missing_name(client):
    response = client.post(
        "/api/inquiries",
        json={"student_name": "", "phone": "9876543210", "course_name": "Python"},
    )
    assert response.status_code == 400
    assert "student_name" in response.get_json()["errors"]


def test_create_inquiry_invalid_phone(client):
    response = client.post(
        "/api/inquiries",
        json={"student_name": "Rohit", "phone": "12345", "course_name": "Python"},
    )
    assert response.status_code == 400
    assert "phone" in response.get_json()["errors"]


def test_create_inquiry_invalid_course(client):
    response = client.post(
        "/api/inquiries",
        json={"student_name": "Rohit", "phone": "9876543210", "course_name": "   "},
    )
    assert response.status_code == 400
    assert "course_name" in response.get_json()["errors"]


def test_create_inquiry_missing_json(client):
    response = client.post("/api/inquiries", data="not-json",
                           content_type="text/plain")
    assert response.status_code == 400


def test_duplicate_inquiry_blocked(client):
    create_inquiry(client)
    response = create_inquiry(client)
    assert response.status_code == 409
    assert (
        response.get_json()["error"]
        == "This student already has an open inquiry for this course."
    )


def test_duplicate_allowed_after_closing(client):
    first = create_inquiry(client).get_json()
    update = client.patch(
        f"/api/inquiries/{first['id']}", json={"status": "Closed"}
    )
    assert update.status_code == 200

    response = create_inquiry(client)
    assert response.status_code == 201


def test_get_inquiries_filter_by_status(client):
    first = create_inquiry(client, name="Alice", phone="9000000001").get_json()
    create_inquiry(client, name="Bob", phone="9000000002", course="Java")
    client.patch(f"/api/inquiries/{first['id']}", json={"status": "Enrolled"})

    response = client.get("/api/inquiries?status=Enrolled")
    data = response.get_json()
    assert response.status_code == 200
    assert len(data) == 1
    assert data[0]["student_name"] == "Alice"


def test_get_inquiries_filter_by_search(client):
    create_inquiry(client, name="Alice", phone="9000000001")
    create_inquiry(client, name="Bob", phone="9000000002", course="Java")

    by_name = client.get("/api/inquiries?search=ali").get_json()
    assert len(by_name) == 1
    assert by_name[0]["student_name"] == "Alice"

    by_phone = client.get("/api/inquiries?search=0002").get_json()
    assert len(by_phone) == 1
    assert by_phone[0]["student_name"] == "Bob"


def test_get_inquiries_invalid_status_filter(client):
    response = client.get("/api/inquiries?status=Unknown")
    assert response.status_code == 400
    assert "allowed_statuses" in response.get_json()


def test_patch_status_success(client):
    created = create_inquiry(client).get_json()
    response = client.patch(
        f"/api/inquiries/{created['id']}", json={"status": "Enrolled"}
    )
    assert response.status_code == 200
    assert response.get_json()["status"] == "Enrolled"


def test_patch_invalid_status(client):
    created = create_inquiry(client).get_json()
    response = client.patch(
        f"/api/inquiries/{created['id']}", json={"status": "Pending"}
    )
    assert response.status_code == 400
    assert "status" in response.get_json()["errors"]


def test_patch_missing_status_field(client):
    created = create_inquiry(client).get_json()
    response = client.patch(f"/api/inquiries/{created['id']}", json={})
    assert response.status_code == 400


def test_patch_invalid_id(client):
    response = client.patch("/api/inquiries/9999", json={"status": "New"})
    assert response.status_code == 404


def test_delete_inquiry(client):
    created = create_inquiry(client).get_json()
    response = client.delete(f"/api/inquiries/{created['id']}")
    assert response.status_code == 200
    assert response.get_json()["id"] == created["id"]

    # Deleting again should return 404.
    again = client.delete(f"/api/inquiries/{created['id']}")
    assert again.status_code == 404


def test_delete_invalid_id(client):
    response = client.delete("/api/inquiries/12345")
    assert response.status_code == 404


def test_summary_endpoint(client):
    create_inquiry(client, name="Alice", phone="9000000001")
    second = create_inquiry(client, name="Bob", phone="9000000002", course="Java").get_json()
    client.patch(f"/api/inquiries/{second['id']}", json={"status": "Enrolled"})

    response = client.get("/api/inquiries/summary")
    assert response.status_code == 200
    assert response.get_json() == {"total": 2, "new": 1, "enrolled": 1}
