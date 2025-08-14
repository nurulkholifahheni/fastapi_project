import sys, os
import pytest
import uuid
from fastapi.testclient import TestClient

# Pastikan path root project ada di sys.path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app.main import app
from app.database import get_db, Base
from app import models
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Gunakan SQLite untuk testing edge case (independen dari DB utama)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_edge_cases.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override dependency get_db
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
Base.metadata.create_all(bind=engine)

client = TestClient(app)

@pytest.fixture(scope="module")
def test_user_and_token():
    """Buat user test dan kembalikan token"""
    username = f"edgeuser_{uuid.uuid4()}"
    email = f"{username}@example.com"
    
    # Register
    r = client.post("/users", json={
        "username": username,
        "email": email,
        "password": "password123"
    })
    assert r.status_code == 201

    # Login
    r = client.post("/token", data={
        "username": username,
        "password": "password123"
    })
    assert r.status_code == 200
    token = r.json()["access_token"]
    return token

def test_invalid_login():
    """Login dengan password salah"""
    r = client.post("/token", data={
        "username": "tidakada",
        "password": "passwordsalah"
    })
    assert r.status_code == 401

def test_invalid_jwt():
    """Akses endpoint protected dengan JWT palsu"""
    headers = {"Authorization": "Bearer tokenpalsu123"}
    r = client.get("/users/1", headers=headers)
    assert r.status_code == 401

def test_user_not_found(test_user_and_token):
    """Akses user yang tidak ada"""
    headers = {"Authorization": f"Bearer {test_user_and_token}"}
    r = client.get("/users/9999", headers=headers)
    assert r.status_code in (403, 404)

def test_unauthorized_access_to_content(test_user_and_token):
    """Akses content milik user lain"""
    headers = {"Authorization": f"Bearer {test_user_and_token}"}
    
    # Buat content oleh user test
    r = client.post("/content", json={"title": "My Post", "body": "Isi"}, headers=headers)
    assert r.status_code == 201
    content_id = r.json()["id"]

    # Login user baru
    username2 = f"otheruser_{uuid.uuid4()}"
    email2 = f"{username2}@example.com"
    r2 = client.post("/users", json={
        "username": username2,
        "email": email2,
        "password": "password123"
    })
    assert r2.status_code == 201

    r2 = client.post("/token", data={
        "username": username2,
        "password": "password123"
    })
    token2 = r2.json()["access_token"]
    headers2 = {"Authorization": f"Bearer {token2}"}

    # Coba update content user lain
    r3 = client.put(f"/content/{content_id}", json={"title": "Hack", "body": "Hacked!"}, headers=headers2)
    assert r3.status_code in (403, 404)  # tergantung implementasi
