"""End-to-end API tests (FastAPI TestClient). Run:  pytest -q"""
import os

os.environ["DATABASE_URL"] = "sqlite:///./test_mediguard.db"
os.environ["APP_ENV"] = "development"
if os.path.exists("test_mediguard.db"):
    os.remove("test_mediguard.db")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

API = "/api/v1"
PW = "Str0ng@Pass"


def signup_and_login(c, email, name="Test User", phone="9876543210"):
    r = c.post(f"{API}/auth/signup", json={"name": name, "email": email, "phone": phone, "password": PW,
                                           "confirm_password": PW, "terms": True})
    assert r.status_code == 201, r.text
    r = c.post(f"{API}/auth/login", json={"email": email, "password": PW})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["access_token"]}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_auth_validation_and_flow(client):
    bad = client.post(f"{API}/auth/signup", json={"name": "A1", "email": "x", "phone": "123", "password": "weak",
                                                  "confirm_password": "nope", "terms": False})
    assert bad.status_code == 422
    h = signup_and_login(client, "auth@example.com", name="Ansh Kumar")
    assert client.post(f"{API}/auth/signup", json={"name": "Ansh Kumar", "email": "AUTH@example.com",
                                                   "phone": "9876543210", "password": PW,
                                                   "confirm_password": PW, "terms": True}).status_code == 409
    assert client.post(f"{API}/auth/login", json={"email": "auth@example.com", "password": "Wrong@123"}).status_code == 401
    me = client.get(f"{API}/auth/me", headers=h).json()
    assert me["initials"] == "AK" and "password" not in str(me)
    assert client.get(f"{API}/dashboard").status_code == 401


def test_password_reset(client):
    signup_and_login(client, "reset@example.com")
    tok = client.post(f"{API}/auth/forgot-password", json={"email": "reset@example.com"}).json()["dev_reset_token"]
    assert client.post(f"{API}/auth/reset-password", json={"token": tok, "new_password": "New@Pass123"}).status_code == 204
    assert client.post(f"{API}/auth/reset-password", json={"token": tok, "new_password": "Other@Pass1"}).status_code == 400
    assert client.post(f"{API}/auth/login", json={"email": "reset@example.com", "password": "New@Pass123"}).status_code == 200


def test_full_medication_flow(client):
    h = signup_and_login(client, "flow@example.com")
    r = client.post(f"{API}/medicines", headers=h, json={"name": "Warfarin", "dose": "5 mg", "time": "08:00"})
    assert r.status_code == 201 and r.json()["new_warnings"] == []
    r = client.post(f"{API}/medicines", headers=h, json={"name": "Brufen", "dose": "400 mg", "time": "14:00"})
    assert r.json()["new_warnings"][0]["level"] == "High"
    assert client.post(f"{API}/medicines", headers=h, json={"name": "warfarin"}).status_code == 409

    dash = client.get(f"{API}/dashboard", headers=h).json()
    assert dash["stats"]["current_medicines"]["value"] == 2 and dash["safety"]["status"] == "High risk"

    w = client.get(f"{API}/warnings", headers=h).json()
    assert w["summary"]["high"] == 1
    g = client.get(f"{API}/graph", headers=h).json()
    assert len(g["edges"]) == 1 and g["nodes"][0]["relationship_count"] == 1

    sim = client.post(f"{API}/medicines/simulate", headers=h, json={"name": "Aspirin"}).json()
    assert sim["items_to_review"] >= 1

    rem = client.get(f"{API}/reminders", headers=h).json()
    assert rem["total"] == 2
    rid = rem["items"][0]["id"]
    assert client.post(f"{API}/reminders/{rid}/taken", headers=h).status_code == 200
    assert client.post(f"{API}/reminders/{rid}/taken", headers=h).status_code == 200  # idempotent
    assert client.get(f"{API}/reminders", headers=h).json()["taken"] == 1
    assert client.delete(f"{API}/reminders/{rid}/taken", headers=h).status_code == 204

    mid = client.get(f"{API}/medicines", headers=h).json()[1]["id"]
    assert client.patch(f"{API}/medicines/{mid}", headers=h, json={"status": "Stopped"}).json()["status"] == "Stopped"
    assert client.get(f"{API}/warnings", headers=h).json()["summary"]["total"] == 0


def test_history_and_assistant(client):
    h = signup_and_login(client, "hist@example.com")
    client.post(f"{API}/medicines", headers=h, json={"name": "Metformin", "dose": "500 mg"})
    assert client.post(f"{API}/history/snapshots", headers=h, json={"label": "Aug"}).status_code == 201
    client.post(f"{API}/medicines", headers=h, json={"name": "Warfarin", "dose": "5 mg"})
    client.post(f"{API}/medicines", headers=h, json={"name": "Ibuprofen", "dose": "400 mg"})
    cmp_ = client.get(f"{API}/history/compare", headers=h).json()
    assert cmp_["summary"]["added"] == 2 and cmp_["summary"]["new_safety_flags"] == 1
    chat = client.post(f"{API}/assistant/chat", headers=h, json={"message": "Why did I get this warning?"}).json()
    assert chat["grounded"] and "bleeding" in chat["reply"].lower()
    assert len(client.get(f"{API}/assistant/history", headers=h).json()["messages"]) == 2


def test_scanner_text_and_isolation(client):
    a = signup_and_login(client, "owner@example.com")
    b = signup_and_login(client, "other@example.com")
    r = client.post(f"{API}/scanner/match-text", headers=a, json={"lines": ["Amlodipin 5 mg tablets"]}).json()
    assert r["results"][0]["matched_name"] == "Amlodipine" and r["results"][0]["needs_verification"]
    mid = client.post(f"{API}/medicines", headers=a, json={"name": "Metformin"}).json()["medicine"]["id"]
    assert client.get(f"{API}/medicines/{mid}", headers=b).status_code == 404
    assert client.delete(f"{API}/medicines/{mid}", headers=b).status_code == 404
