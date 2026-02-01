from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.core.security import (
    create_access_token,
    create_refresh_token,
    get_password_hash,
    verify_password,
)
from app.models.sessions import Session
from app.models.users import CreateUser, LoginUser, User


class AuthService:
    async def register_user(self, user_data: CreateUser) -> User:
        hashed_pw = get_password_hash(user_data.password)

        user = User(
            full_name=user_data.full_name,
            email=user_data.email,
            hashed_password=hashed_pw,
        )

        try:
            await user.insert()
            return user
        except DuplicateKeyError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="email already registered",
            )

    async def authenticate_user(self, login_data: LoginUser):
        user = await User.find_one(User.email == login_data.email)
        if not user or not verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="incorrect email or password",
            )

        access_token = create_access_token(data={"sub": str(user.id)})
        refresh_token_str = create_refresh_token()
        expires_at = datetime.now(timezone.utc) + timedelta(days=7)

        session = Session(
            user=user.to_ref().id,
            refresh_token=refresh_token_str,
            expires_at=expires_at,
        )

        await session.insert()

        return {
            "access_token": access_token,
            "refresh_token": refresh_token_str,
            "user": user,
        }

    async def refresh_access_token(self, refresh_token: str):
        session = await Session.find_one(Session.refresh_token == refresh_token)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token",
            )

        # Ensure the DB time has the UTC tag attached
        stored_expiry = session.expires_at
        if stored_expiry.tzinfo is None:
            stored_expiry = stored_expiry.replace(tzinfo=timezone.utc)

        if stored_expiry < datetime.now(timezone.utc):
            await session.delete()  # Cleanup
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token expired",
            )
        user = await User.get(session.user.ref.id)
        if not user:
            raise HTTPException(status_code=401, detail="User account not found")

        new_access_token = create_access_token(data={"sub": str(user.id)})

        return {"access_token": new_access_token, "user": user}

    async def logout(self, refresh_token: str):
        # Simply delete the session
        session = await Session.find_one(Session.refresh_token == refresh_token)
        if session:
            await session.delete()
