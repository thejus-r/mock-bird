from fastapi import APIRouter, Request
from messaging.events import TTSRequestEvent
from pydantic import BaseModel


class Req(BaseModel):
    text: str


router = APIRouter(prefix="/tts", tags=["TTS"])


@router.post("/")
async def create_tts_request(request: Request):
    r = TTSRequestEvent(request_id="uuid", text_input="Hello World")
    await request.app.state.mq.publish("tts_request", r)
    return {"new": "data"}
