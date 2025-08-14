# app/schemas.py
from pydantic import BaseModel, Field, EmailStr
from typing import Optional

# Users
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=6)

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr

    model_config = {"from_attributes": True}

# Auth
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

# Content
class ContentBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    body: Optional[str] = None

class ContentCreate(ContentBase):
    pass

class ContentUpdate(BaseModel):
    title: Optional[str] = None
    body: Optional[str] = None

class ContentOut(BaseModel):
    id: int
    title: str
    body: Optional[str]
    user_id: int

    model_config = {"from_attributes": True}
