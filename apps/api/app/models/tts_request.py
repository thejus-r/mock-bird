from datetime import datetime, timezone
from typing import Optional

from beanie import Document, Link
from pydantic import BaseModel, Field

from models.enums import TTSStatus
from models.users import User


class TTSCreate(BaseModel):
    text: str = Field(..., max_length=5000)
    voice: str = "auto"


class TTSResponse(BaseModel):
    request_id: str
    status: TTSStatus
    text_input: str
    audio_url: Optional[str]
    created_at: datetime


class TTSRequest(Document):
    user: Link[User]
    request_id: str = Field(..., description="public uuid for tracking")
    text_input: str
    audio_url: Optional[str] = None
    status: TTSStatus = TTSStatus.QUEUED

    duration_seconds: float = 0.0
    char_count: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "tts_requests"
