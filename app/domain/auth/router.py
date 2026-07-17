from fastapi import APIRouter, Depends, Header, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db, redis_client
from app.domain.auth.schemas import UserRegister, UserLogin, TokenResponse
from app.domain.auth.repository import AuthRepository
from app.domain.auth.service import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])

def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    # Wire dependencies dynamically per request thread
    repo = AuthRepository(db, redis_client)
    return AuthService(repo)

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(payload: UserRegister, service: AuthService = Depends(get_auth_service)):
    return await service.register_user(payload)

@router.post("/login", response_model=TokenResponse)
async def login(payload: UserLogin, service: AuthService = Depends(get_auth_service)):
    return await service.login_user(payload)

@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(authorization: str = Header(...), service: AuthService = Depends(get_auth_service)):
    return await service.logout_user(authorization)
