import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app


@pytest.fixture()
def client():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    app = create_app({"TESTING": True, "DB_PATH": path})
    with app.test_client() as test_client:
        yield test_client
    try:
        os.remove(path)
    except OSError:
        pass


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_create_and_list_contacts(client):
    res = client.post(
        "/api/contacts",
        json={
            "name": "Alice Johnson",
            "phone": "+1 (555) 234-5678",
            "email": "ALICE@Example.com",
            "notes": "Product lead",
        },
    )
    assert res.status_code == 201
    created = res.get_json()
    assert created["name"] == "Alice Johnson"
    assert created["phone"] == "+1 (555) 234-5678"
    assert created["email"] == "alice@example.com"
    assert created["notes"] == "Product lead"

    list_res = client.get("/api/contacts")
    assert list_res.status_code == 200
    body = list_res.get_json()
    assert body["total"] == 1
    assert body["contacts"][0]["id"] == created["id"]


def test_phone_validation_rejects_invalid_values(client):
    invalid_phones = [
        "",
        "12345",
        "1234567890123456",
        "abc-def-ghij",
        "0000000000",
        "111-111-1111",
        "(555 234-5678",
    ]
    for phone in invalid_phones:
        res = client.post(
            "/api/contacts",
            json={"name": "Test User", "phone": phone},
        )
        assert res.status_code == 400, f"Expected 400 for phone={phone!r}"
        assert "phone" in res.get_json()["details"]


def test_duplicate_phone_detection(client):
    first = client.post(
        "/api/contacts",
        json={"name": "Bob Smith", "phone": "555-234-5678"},
    )
    assert first.status_code == 201

    dup = client.post(
        "/api/contacts",
        json={"name": "Bobby", "phone": "(555) 234 5678"},
    )
    assert dup.status_code == 409
    assert "phone" in dup.get_json()["details"]


def test_edit_contact_and_keep_own_phone(client):
    created = client.post(
        "/api/contacts",
        json={"name": "Carol", "phone": "+91 98765 43210"},
    ).get_json()

    updated = client.put(
        f"/api/contacts/{created['id']}",
        json={
            "name": "Carol Davis",
            "phone": "+91-98765-43210",
            "email": "carol@example.com",
            "notes": "Updated note",
        },
    )
    assert updated.status_code == 200
    data = updated.get_json()
    assert data["name"] == "Carol Davis"
    assert data["email"] == "carol@example.com"

    patched = client.patch(
        f"/api/contacts/{created['id']}",
        json={"notes": "Patched note"},
    )
    assert patched.status_code == 200
    assert patched.get_json()["notes"] == "Patched note"


def test_search_and_delete(client):
    c1 = client.post(
        "/api/contacts",
        json={"name": "David Lee", "phone": "555-111-2233", "email": "david@work.io"},
    ).get_json()
    client.post(
        "/api/contacts",
        json={"name": "Eva Green", "phone": "555-444-5566", "notes": "Designer"},
    )

    by_name = client.get("/api/contacts?q=eva").get_json()
    assert by_name["total"] == 1
    assert by_name["contacts"][0]["name"] == "Eva Green"

    by_digits = client.get("/api/contacts?q=1112233").get_json()
    assert by_digits["total"] == 1
    assert by_digits["contacts"][0]["id"] == c1["id"]

    by_notes = client.get("/api/contacts?q=designer").get_json()
    assert by_notes["total"] == 1

    deleted = client.delete(f"/api/contacts/{c1['id']}")
    assert deleted.status_code == 200
    assert client.get(f"/api/contacts/{c1['id']}").status_code == 404
    assert client.get("/api/contacts").get_json()["total"] == 1
