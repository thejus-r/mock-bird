from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.models.users import AuthResponse, CreateUser, LoginUser, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])
auth_service = AuthService()


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
async def register(user_data: CreateUser):
    return await auth_service.register_user(user_data)


# login user, returns the access_token along with user details
@router.post("/login", response_model=AuthResponse)
async def login(login_data: LoginUser, response: Response):
    result = await auth_service.authenticate_user(login_data)
    access_token = result["access_token"]
    refresh_token = result["refresh_token"]
    user = result["user"]

    # 7 Days for session expiry
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)

    response.set_cookie(key="refresh_token", value=refresh_token, expires=expires_at)

    return {"access_token": access_token, "user": user}


@router.get("/refresh", response_model=AuthResponse)
async def refresh_token(request: Request):
    token = request.cookies["refresh_token"]
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="refresh token not found"
        )

    result = await auth_service.refresh_access_token(token)
    access_token = result["access_token"]
    user = result["user"]

    return {"access_token": access_token, "user": user}
