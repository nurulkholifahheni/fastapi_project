# scripts/hash_existing_users.py
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise SystemExit("DATABASE_URL missing")

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

# mapping username -> plain password you want to set
to_set = {
    "heni": "password123",
    "nurul": "password456"
}

for username, plain in to_set.items():
    hashed = pwd.hash(plain)
    session.execute(
        text("UPDATE users SET password_hash = :hash WHERE username = :username"),
        {"hash": hashed, "username": username}
    )
    print(f"Updated {username}")
session.commit()
session.close()
