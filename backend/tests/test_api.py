"""Automated API tests for SkillWise AI backend."""

import os
import sys
from pathlib import Path

# Use a separate test SQLite database
os.environ["DATABASE_URL"] = "sqlite:///./test_skillwise.db"

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

client = TestClient(app)


@pytest.fixture(autouse=True, scope="module")
def setup_and_teardown_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    db_file = Path("test_skillwise.db")
    if db_file.exists():
        try:
            db_file.unlink()
        except OSError:
            pass


def test_health_and_config():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    cfg = client.get("/api/config/status")
    assert cfg.status_code == 200
    assert "ai_configured" in cfg.json()


def test_protected_route_requires_auth():
    res = client.get("/api/profile")
    assert res.status_code == 401


def test_register_login_and_profile_flow():
    # Mismatched passwords fail validation
    bad_reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Test User",
            "email": "testuser@example.com",
            "password": "Password123!",
            "confirm_password": "DifferentPassword123!",
        },
    )
    assert bad_reg.status_code == 422

    # Valid registration
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Aarav Sharma",
            "email": "aarav@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert "access_token" in data
    token = data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Fetch profile
    prof = client.get("/api/profile", headers=headers)
    assert prof.status_code == 200
    assert prof.json()["email"] == "aarav@example.com"

    # Update profile
    upd = client.put(
        "/api/profile",
        headers=headers,
        json={"desired_role": "Data Scientist", "weekly_hours": 14},
    )
    assert upd.status_code == 200
    assert upd.json()["desired_role"] == "Data Scientist"
    assert upd.json()["weekly_hours"] == 14


def test_skill_gap_analysis_deterministic():
    login = client.post(
        "/api/auth/login",
        json={"email": "aarav@example.com", "password": "Password123!", "remember_me": True},
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    payload = {
        "education": "B.Tech Computer Science",
        "technical_skills": [
            {"name": "Python", "proficiency": 80},
            {"name": "SQL", "proficiency": 75},
        ],
        "soft_skills": [{"name": "Communication", "proficiency": 80}],
        "programming_languages": ["Python"],
        "experience_level": "Beginner",
        "desired_role": "Data Scientist",
        "weekly_hours": 12,
        "interests": ["Machine Learning"],
    }
    res1 = client.post("/api/skills/analyze", headers=headers, json=payload)
    res2 = client.post("/api/skills/analyze", headers=headers, json=payload)
    assert res1.status_code == 200
    assert res2.status_code == 200
    # Deterministic weighted methodology must yield identical score for identical input
    assert res1.json()["readiness_score"] == res2.json()["readiness_score"]
    assert 0 < res1.json()["readiness_score"] < 100
    assert len(res1.json()["missing_skills"]) > 0


def test_roadmap_generation_and_progress():
    login = client.post(
        "/api/auth/login",
        json={"email": "aarav@example.com", "password": "Password123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    gen = client.post(
        "/api/roadmap/generate",
        headers=headers,
        json={
            "target_role": "Data Scientist",
            "weekly_hours": 12,
            "experience_level": "Beginner",
            "missing_skills": ["Statistics & Probability", "Machine Learning"],
        },
    )
    assert gen.status_code == 200
    roadmap = gen.json()
    assert len(roadmap["levels"]) == 4
    first_milestone_id = roadmap["levels"][0]["milestones"][0]["id"]

    prog = client.put(
        "/api/progress",
        headers=headers,
        json={
            "roadmap_id": roadmap["id"],
            "milestone_id": first_milestone_id,
            "completed": True,
            "hours_logged": 2.0,
        },
    )
    assert prog.status_code == 200
    assert prog.json()["completion_percentage"] > 0


def test_careers_and_password_reset():
    careers = client.get("/api/careers")
    assert careers.status_code == 200
    assert careers.json()["total"] == 10

    forgot = client.post("/api/auth/forgot-password", json={"email": "aarav@example.com"})
    assert forgot.status_code == 200
    reset_token = forgot.json()["reset_token"]

    reset = client.post(
        "/api/auth/reset-password",
        json={
            "token": reset_token,
            "new_password": "NewPassword456!",
            "confirm_password": "NewPassword456!",
        },
    )
    assert reset.status_code == 200

    relogin = client.post(
        "/api/auth/login",
        json={"email": "aarav@example.com", "password": "NewPassword456!"},
    )
    assert relogin.status_code == 200
