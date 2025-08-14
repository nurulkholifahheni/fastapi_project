import sys, os

# Pastikan path project root (tempat folder 'app') ada di sys.path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
import pytest
import uuid
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app

# Pastikan path root project masuk ke sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Gunakan SQLite untuk testing agar aman
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override dependency get_db agar pakai DB testing
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# Buat semua tabel
Base.metadata.create_all(bind=engine)

client = TestClient(app)

# -------------------
# Fixtures
# -------------------
@pytest.fixture(scope="module")
def test_user():
    """Membuat user baru untuk testing dan mengembalikan datanya."""
    username = f"testuser_{uuid.uuid4().hex[:6]}"
    password = "password123"
    email = f"{username}@example.com"

    # Register user
    r = client.post("/users", json={
        "username": username,
        "email": email,
        "password": password
    })
    assert r.status_code == 201, f"Register gagal: {r.text}"

    return {"username": username, "password": password, "id": r.json()["id"]}

@pytest.fixture(scope="module")
def token(test_user):
    """Login dan ambil token JWT untuk user testing."""
    r = client.post("/token", data={
        "username": test_user["username"],
        "password": test_user["password"]
    })
    assert r.status_code == 200, f"Login gagal: {r.text}"
    return r.json()["access_token"]

# -------------------
# Authentication Test
# -------------------
def test_login_success(token):
    assert token is not None

def test_login_failed():
    r = client.post("/token", data={
        "username": "salahuser",
        "password": "salahpass"
    })
    assert r.status_code == 401

# -------------------
# User CRUD Test
# -------------------
def test_get_user_detail(test_user, token):
    headers = {"Authorization": f"Bearer {token}"}
    r = client.get(f"/users/{test_user['id']}", headers=headers)
    assert r.status_code == 200
    assert r.json()["username"] == test_user["username"]

def test_update_user(test_user, token):
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"username": "updateduser", "email": "updated@example.com"}
    r = client.put(f"/users/{test_user['id']}", json=payload, headers=headers)
    assert r.status_code == 200
    assert r.json()["username"] == "updateduser"

    # Rollback username
    rollback_payload = {"username": test_user["username"], "email": f"{test_user['username']}@example.com"}
    client.put(f"/users/{test_user['id']}", json=rollback_payload, headers=headers)

# -------------------
# Content CRUD Test
# -------------------
def test_create_content(token):
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": "Konten Test", "body": "Isi konten test"}
    r = client.post("/content", json=payload, headers=headers)
    assert r.status_code == 201
    assert r.json()["title"] == "Konten Test"

def test_list_content(token):
    headers = {"Authorization": f"Bearer {token}"}
    r = client.get("/content", headers=headers)
    assert r.status_code == 200
    assert isinstance(r.json(), list)

def test_update_content(token):
    headers = {"Authorization": f"Bearer {token}"}
    contents = client.get("/content", headers=headers).json()
    if contents:
        content_id = contents[0]["id"]
        payload = {"title": "Konten Update", "body": "Isi konten diupdate"}
        r = client.put(f"/content/{content_id}", json=payload, headers=headers)
        assert r.status_code == 200
        assert r.json()["title"] == "Konten Update"

def test_delete_content(token):
    headers = {"Authorization": f"Bearer {token}"}
    # Buat konten dulu
    payload = {"title": "Konten Hapus", "body": "Ini akan dihapus"}
    create_res = client.post("/content", json=payload, headers=headers)
    content_id = create_res.json()["id"]
    # Hapus konten
    r = client.delete(f"/content/{content_id}", headers=headers)
    assert r.status_code == 204

# -------------------
# Database Interaction Test
# -------------------
def test_database_interaction():
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    assert "users" in tables
    assert "content" in tables
