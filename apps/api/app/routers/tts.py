import uuid

from dependencies import get_current_user_id, get_tts_service
from fastapi import APIRouter, Depends, Request
from models.tts import TTSRequestPayload
from pydantic import BaseModel
from services.tts_service import TTSService


class Req(BaseModel):
    text: str


router = APIRouter(prefix="/tts", tags=["TTS"])


@router.post("/")
async def create_tts_request(
    payload: TTSRequestPayload,
    tts_service: TTSService = Depends(get_tts_service),
    user_id: uuid.UUID = Depends(get_current_user_id),
):

    await tts_service.send_tts_request(payload=payload, user_id=user_id)

    return {"new": "data"}


# To get the list of requests by the current user
@router.get("/")
async def list_tts_requests(request: Request):
    return {"data": "list of requests"}


@router.get("/:id")
async def get_audio_file():
    return {"data": "audio_stream"}
