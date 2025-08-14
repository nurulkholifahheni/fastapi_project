import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
import sys


# Tambahkan root project ke sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import models
from app.database import Base
from app.auth import get_password_hash

# Load .env
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL not found in .env")

# Setup DB connection
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

# Data contoh user & content
seed_data = [
    {
        "username": "heni",
        "email": "heni@example.com",
        "password": "password123",
        "contents": [
            {"title": "Judul Pertama Heni", "body": "Isi konten pertama milik Heni"},
            {"title": "Judul Kedua Heni", "body": "Isi konten kedua milik Heni"},
        ]
    },
    {
        "username": "nurul",
        "email": "nurul@example.com",
        "password": "password456",
        "contents": [
            {"title": "Judul Pertama Nurul", "body": "Isi konten pertama milik Nurul"},
        ]
    }
]

for user_data in seed_data:
    # Cek apakah user sudah ada
    user = db.scalar(select(models.User).where(models.User.username == user_data["username"]))
    
    if not user:
        # Buat user baru
        hashed_pw = get_password_hash(user_data["password"])
        user = models.User(
            username=user_data["username"],
            email=user_data["email"],
            password_hash=hashed_pw
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"✅ User '{user.username}' dibuat.")
    else:
        print(f"ℹ User '{user.username}' sudah ada, skip.")

    # Tambahkan content untuk user ini
    for content in user_data["contents"]:
        existing_content = db.scalar(
            select(models.Content)
            .where(models.Content.user_id == user.id)
            .where(models.Content.title == content["title"])
        )
        if existing_content:
            print(f"ℹ Konten '{content['title']}' untuk user '{user.username}' sudah ada, skip.")
        else:
            new_content = models.Content(
                user_id=user.id,
                title=content["title"],
                body=content["body"]
            )
            db.add(new_content)
            print(f"✅ Konten '{content['title']}' untuk user '{user.username}' ditambahkan.")

# Commit semua perubahan
db.commit()
db.close()
