import asyncio
import logging
from uuid import uuid4

from messaging.events import TTSRequestEvent, TTSResponseEvent, TTSStatus
from messaging.mq import AsyncMQ
from storage import S3Storage

from app.llm import TTSModel

logger = logging.getLogger("worker.service")


class TTSWorkerService:
    def __init__(self, mq: AsyncMQ, storage: S3Storage, tts_model: TTSModel):
        self.mq = mq
        self.storage = storage
        self.tts_model = tts_model

        self.RESPONSE_QUEUE = "event_tts_generated"

    async def handle_tts_request(self, event: TTSRequestEvent):
        logger.info(f"[worker]: processing tts request for: {event.text_input}")

        try:
            object_key = str(uuid4())

            buffer = await asyncio.to_thread(
                self.tts_model.generate_audio, event.text_input
            )
            logger.info("audio generated successfully.")

            self.storage.upload(object_key + ".wav", "audio/wav", data=buffer)
            response_event = TTSResponseEvent(
                request_id=event.request_id,
                audio_key=object_key,
                status=TTSStatus.COMPLETED,
            )

            await self.mq.publish(self.RESPONSE_QUEUE, response_event)
            logger.info(f"successfully published completion for {event.request_id}")

        except Exception as e:
            logger.error(f"error during generation: {e}")
