import uuid
from enum import Enum

from pydantic import BaseModel, ConfigDict


class TTSStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class BaseEvent(BaseModel):
    model_config = ConfigDict(frozen=True)


class TTSRequestEvent(BaseEvent):
    request_id: uuid.UUID
    text_input: str


class TTSResponseEvent(BaseEvent):
    request_id: uuid.UUID
    audio_key: str  # stores the key for the blob
    status: TTSStatus
