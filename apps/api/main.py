from contextlib import asynccontextmanager

from beanie import init_beanie
from fastapi import FastAPI
from messaging import AsyncMQ, RabbitMQSettings
from motor.motor_asyncio import AsyncIOMotorClient
from uvicorn import run

from app.core.config import settings
from app.core.database import db
from app.models.sessions import Session
from app.models.users import User
from app.routers import auth, tts

mq = AsyncMQ(RabbitMQSettings())


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.client = AsyncIOMotorClient(settings.DB_URI)

    if not db.client:
        raise Exception("")

    database = db.client[settings.DB_NAME]
    await init_beanie(
        database=database,  # type: ignore
        document_models=[User, Session],
    )

    await mq.connect()
    app.state.mq = mq

    yield
    await mq.close()
    db.client.close()


app = FastAPI(lifespan=lifespan)

app.include_router(auth.router)
app.include_router(tts.router)


if __name__ == "__main__":
    run("main:app", port=5000, log_level="info")
