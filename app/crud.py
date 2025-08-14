# app/crud.py
from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models
from .auth import get_password_hash

# Users
def create_user(db: Session, username: str, email: str, password: str) -> models.User:
    hashed = get_password_hash(password)
    user = models.User(username=username, email=email, password_hash=hashed)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_user_by_id(db: Session, user_id: int) -> Optional[models.User]:
    return db.get(models.User, user_id)

def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.scalar(select(models.User).where(models.User.username == username))

def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.scalar(select(models.User).where(models.User.email == email))

def update_user(db: Session, user: models.User, new_username: Optional[str], new_email: Optional[str], new_password: Optional[str]) -> models.User:
    if new_username:
        user.username = new_username
    if new_email:
        user.email = new_email
    if new_password:
        user.password_hash = get_password_hash(new_password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def delete_user(db: Session, user: models.User) -> None:
    db.delete(user)
    db.commit()

# Content
def create_content(db: Session, user_id: int, title: str, body: Optional[str]) -> models.Content:
    c = models.Content(user_id=user_id, title=title, body=body)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

def list_my_content(db: Session, user_id: int) -> List[models.Content]:
    stmt = select(models.Content).where(models.Content.user_id == user_id).order_by(models.Content.created_at.desc())
    return list(db.scalars(stmt).all())

def get_content_by_id(db: Session, content_id: int) -> Optional[models.Content]:
    return db.get(models.Content, content_id)

def update_content(db: Session, content: models.Content, title: Optional[str], body: Optional[str]) -> models.Content:
    if title is not None:
        content.title = title
    if body is not None:
        content.body = body
    db.add(content)
    db.commit()
    db.refresh(content)
    return content

def delete_content(db: Session, content: models.Content) -> None:
    db.delete(content)
    db.commit()
