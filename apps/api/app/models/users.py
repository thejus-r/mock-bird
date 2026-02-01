from datetime import datetime, timezone
from typing import Annotated

from beanie import Document, Indexed
from pydantic import BaseModel, EmailStr, Field


class CreateUser(BaseModel):
    full_name: str
    email: str
    password: str


class LoginUser(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    email: EmailStr
    full_name: str
    created_at: datetime


class AuthResponse(BaseModel):
    access_token: str
    user: UserResponse


class User(Document):
    email: Annotated[str, Indexed(unique=True)]
    full_name: str
    hashed_password: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "users"
