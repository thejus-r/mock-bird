import asyncio
from contextlib import asynccontextmanager

from beanie import init_beanie
from core.config import settings
from core.database import db
from fastapi import FastAPI
from messaging import AsyncMQ, RabbitMQSettings
from models.sessions import Session
from models.tts import TTSRequest
from models.users import User
from motor.motor_asyncio import AsyncIOMotorClient
from routers import auth, tts
from services.tts_service import TTSService
from uvicorn import run

mq = AsyncMQ(RabbitMQSettings())


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.client = AsyncIOMotorClient(settings.DB_URI)

    if not db.client:
        raise Exception("")

    database = db.client[settings.DB_NAME]
    await init_beanie(
        database=database,  # type: ignore
        document_models=[User, Session, TTSRequest],
    )

    await mq.connect()
    app.state.mq = mq

    tts_service = TTSService(mq)
    listener_task = asyncio.create_task(tts_service.start_listening())
    yield

    try:
        await listener_task
    except asyncio.CancelledError:
        pass
        await mq.close()
        db.client.close()


app = FastAPI(lifespan=lifespan)

app.include_router(auth.router)
app.include_router(tts.router)


if __name__ == "__main__":
    run("main:app", port=5000, log_level="info")
