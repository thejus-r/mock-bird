import asyncio
import io
import logging
import signal

import soundfile as sf
from messaging.events import TTSRequestEvent
from messaging.mq import AsyncMQ, RabbitMQSettings
from storage import S3Storage, storageSettings

from app.config import ttsModelSettings
from app.llm import TTSModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("worker")

storage_bucket = S3Storage(storageSettings)

tts_model = TTSModel(ttsModelSettings)
tts_model.generate_audio("Hello World")


async def handle_user_created(event: TTSRequestEvent):
    logger.info(f"👷 WORKER: Processing new user {event.text_input}")

    try:
        buffer = await asyncio.to_thread(tts_model.generate_audio, event.text_input)

        logger.info(f"Audio generated successfully for: {event.text_input}")

        storage_bucket.upload(event.text_input, "mimetype/audio", data=buffer)
        logger.info("Uploaded as audiofile")

    except Exception as e:
        logger.error(f" Error during generation: {e}")


async def main():
    mq = AsyncMQ(RabbitMQSettings())

    loop = asyncio.get_running_loop()
    stop_event = asyncio.Event()

    def stop():
        logger.info("🛑 Stopping worker...")
        stop_event.set()

        # Register signal handlers for robust Docker shutdown

    loop.add_signal_handler(signal.SIGINT, stop)
    loop.add_signal_handler(signal.SIGTERM, stop)

    try:
        await mq.connect()

        await mq.subscribe(
            queue_name="tts_request", handler=handle_user_created, model=TTSRequestEvent
        )
        logger.info("👀 Listening for messages... (Press Ctrl+C to stop)")
        await stop_event.wait()
    except Exception as e:
        logger.error(f"Worker failed: {e}")
    finally:
        await mq.close()
        logger.info("👋 Worker shutdown complete")


if __name__ == "__main__":
    asyncio.run(main())
