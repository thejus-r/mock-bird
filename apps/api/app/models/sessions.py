from datetime import datetime, timezone

from beanie import Document, Link
from models.users import User
from pydantic import Field


class Session(Document):
    user: Link[User]
    refresh_token: str
    expires_at: datetime
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "sessions"
