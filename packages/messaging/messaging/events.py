from pydantic import BaseModel, ConfigDict


class BaseEvent(BaseModel):
    model_config = ConfigDict(frozen=True)


class TTSRequestEvent(BaseEvent):
    request_id: str
    text_input: str


class TTSResponseEvent(BaseEvent):
    request_id: str
    audio_key: str  # stores the key for the blob
    status: str
