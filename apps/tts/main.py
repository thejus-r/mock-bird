import asyncio
import logging
import signal

from messaging.events import TTSRequestEvent
from messaging.mq import AsyncMQ, RabbitMQSettings
from storage import S3Storage, storageSettings

from app.config import ttsModelSettings
from app.llm import TTSModel
from app.service import TTSWorkerService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("worker.main")


async def main():
    mq = AsyncMQ(RabbitMQSettings())
    storage = S3Storage(storageSettings)
    tts_model = TTSModel(ttsModelSettings)

    worker_service = TTSWorkerService(mq=mq, storage=storage, tts_model=tts_model)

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
            queue_name="event_tts_request",
            handler=worker_service.handle_tts_request,
            model=TTSRequestEvent,
        )
        logger.info("listening for messages... (Press Ctrl+C to stop)")
        await stop_event.wait()
    except Exception as e:
        logger.error(f"worker failed: {e}")
    finally:
        await mq.close()
        logger.info("worker shutdown complete")


if __name__ == "__main__":
    asyncio.run(main())
