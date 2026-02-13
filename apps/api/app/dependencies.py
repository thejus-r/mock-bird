import jwt
from core.config import settings
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from messaging import AsyncMQ
from services.tts_service import TTSService


def get_message_queue(request: Request):
    return request.app.state.mq


def get_tts_service(mq: AsyncMQ = Depends(get_message_queue)) -> TTSService:
    return TTSService(mq)


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")


async def get_current_user_id(token: str = Depends(oauth2_scheme)) -> str:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, settings.ALGORITHM)
        user_id: str | None = payload.get("sub")
        if user_id is None:
            raise credentials_exception

        return user_id
    except jwt.DecodeError:
        raise credentials_exception
