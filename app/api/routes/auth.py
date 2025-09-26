from fastapi import APIRouter, HTTPException, Depends, status, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from app.models.user import UserCreate, UserLogin, RefreshTokenRequest
from app.services.auth_service import AuthService
from app.repositories.user_repository import UserRepository
import logging

logger = logging.getLogger(__name__)
router = APIRouter()
limiter = Limiter(key_func=get_remote_address)

def get_auth_service():
    user_repository = UserRepository()
    return AuthService(user_repository)

@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
@limiter.limit("5/minute")
async def register(
    request: Request,
    user_data: UserCreate,
    auth_service: AuthService = Depends(get_auth_service)
):
    user_repo = UserRepository()
    existing_user = await user_repo.find_by_email(user_data.email)
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered"
        )
    
    await auth_service.register(user_data)
    return {"message": "user registered successfully!"}

@router.post("/login", response_model=dict, status_code=status.HTTP_200_OK)
@limiter.limit("10/minute")
async def login(
    request: Request,
    login_data: UserLogin,
    auth_service: AuthService = Depends(get_auth_service)
):
    result = await auth_service.login(login_data.email, login_data.password)
    
    if not result["is_authenticated"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid Credentials"
        )
    
    return {
        "tokens": result["tokens"],
        "user": result["user"]
    }

@router.post("/refresh-token", response_model=dict, status_code=status.HTTP_200_OK)
async def refreshToken(
    refresh_data: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    accessToken = auth_service.refreshToken(refresh_data.refreshToken)
    
    if not accessToken:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid Refresh Token"
        )
    
    return {"accessToken": accessToken}