import uuid

from beanie import PydanticObjectId
from dependencies import get_current_user_id, get_tts_service
from fastapi import APIRouter, Depends, HTTPException, Request, status
from models.tts import TTSRequest, TTSRequestPayload
from pydantic import BaseModel
from services.tts_service import TTSService


class Req(BaseModel):
    text: str


router = APIRouter(prefix="/tts", tags=["TTS"])


@router.post("/")
async def create_tts_request(
    payload: TTSRequestPayload,
    tts_service: TTSService = Depends(get_tts_service),
    user_id: str = Depends(get_current_user_id),
):
    # user_id is an ObjectId string from JWT
    request_id = await tts_service.send_tts_request(
        payload=payload, user_id=PydanticObjectId(user_id)
    )
    return {
        "request_id": str(request_id),
        "status": "queued",
        "message": "TTS request submitted successfully",
    }


# To get the list of requests by the current user
@router.get("/")
async def list_tts_requests(
    request: Request,
    user_id: str = Depends(get_current_user_id),
):
    from models.users import User

    # Convert string user_id to ObjectId
    user_obj_id = PydanticObjectId(user_id)
    user = await User.get(user_obj_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Query using MongoDB's native syntax for Link fields
    requests = await TTSRequest.find({"user.$id": user.id}).to_list()

    return {
        "requests": [
            {
                "id": str(r.request_id),
                "text": r.text_input[:100] + "..."
                if len(r.text_input) > 100
                else r.text_input,
                "status": r.status,
                "created_at": r.created_at.isoformat() if r.created_at else None,
                "audio_url": r.audio_url,
            }
            for r in requests
        ]
    }


@router.get("/{request_id}")
async def get_tts_request(
    request_id: uuid.UUID,
    user_id: str = Depends(get_current_user_id),
):
    """Get a specific TTS request by ID."""
    from models.users import User

    # Convert string user_id to ObjectId
    user_obj_id = PydanticObjectId(user_id)
    user = await User.get(user_obj_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    tts_request = await TTSRequest.find_one(
        {"request_id": request_id, "user.$id": user.id}
    )

    if not tts_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Request not found"
        )

    return {
        "request_id": str(tts_request.request_id),
        "text": tts_request.text_input,
        "status": tts_request.status,
        "audio_url": tts_request.audio_url,
        "created_at": tts_request.created_at.isoformat()
        if tts_request.created_at
        else None,
    }
