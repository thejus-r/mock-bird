import uuid
from datetime import datetime, timezone
from uuid import uuid4

from beanie import PydanticObjectId
from fastapi import HTTPException, status
from messaging.events import TTSRequestEvent, TTSResponseEvent
from messaging.mq import AsyncMQ
from models.tts import TTSRequest, TTSRequestPayload
from models.users import User


class TTSService:
    def __init__(self, mq: AsyncMQ) -> None:
        self.mq = mq
        self.QUEUE_REQUEST = "event_tts_request"
        self.QUEUE_RESPONSE = "event_tts_generated"

    async def send_tts_request(
        self, payload: TTSRequestPayload, user_id: PydanticObjectId
    ):

        user = await User.get(user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="user not found",
            )

        new_request_id = uuid4()
        new_request = TTSRequest(
            user=user.to_ref().id,
            request_id=new_request_id,
            text_input=payload.text,
            created_at=datetime.now(timezone.utc),
        )

        await new_request.insert()

        new_request_event = TTSRequestEvent(
            request_id=new_request_id, text_input=payload.text
        )

        await self.mq.publish(self.QUEUE_REQUEST, new_request_event)

        return new_request_id

    # This should be paginated
    async def get_audio_list(self):
        # get list of generated audio
        audio_requests = await TTSRequest.find_all().to_list()
        return audio_requests

    async def start_listening(self):

        await self.mq.subscribe(
            queue_name=self.QUEUE_RESPONSE,
            handler=self._handle_tts_generated,
            model=TTSResponseEvent,
        )

    async def _handle_tts_generated(self, event: TTSResponseEvent):
        try:
            request_id = event.request_id

            tts_request = await TTSRequest.find_one(TTSRequest.request_id == request_id)
            if tts_request:
                tts_request.status = event.status
                tts_request.audio_url = event.audio_key
                await tts_request.save()
                print(f"Successfully updated TTSRequest {request_id}")
            else:
                print(f"TTSRequest {request_id} not found.")
        except Exception as e:
            print(f"System error while processing {event.request_id}: {e}")
            raise
