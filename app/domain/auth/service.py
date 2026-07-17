from datetime import datetime, timezone
import jwt
from fastapi import HTTPException, status
from app.domain.auth.repository import AuthRepository
from app.domain.auth.schemas import UserRegister, UserLogin, TokenResponse
from app.core.security import hash_password, verify_password, create_access_token
from app.config import settings

class AuthService:
    def __init__(self, repository: AuthRepository):
        self.repo = repository

    async def register_user(self, payload: UserRegister):
        existing = await self.repo.get_user_by_email(payload.email)
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        hashed = hash_password(payload.password)
        await self.repo.create_user(payload.email, hashed)
        return {"message": "User registered successfully"}

    async def login_user(self, payload: UserLogin) -> TokenResponse:
        user = await self.repo.get_user_by_email(payload.email)
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Incorrect email or password"
            )
        
        token = create_access_token(data={"sub": str(user.id), "email": user.email})
        return TokenResponse(access_token=token)

    async def logout_user(self, authorization_header: str):
        try:
            token = authorization_header.split(" ")[1]
            payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.ALGORITHM])
            ttl = int(payload.get("exp") - datetime.now(timezone.utc).timestamp())
            
            if ttl > 0:
                await self.repo.blacklist_token(token, ttl)
            return {"message": "Successfully logged out"}
        except (jwt.PyJWTError, IndexError, TypeError):
            raise HTTPException(status_code=400, detail="Invalid token formatting")
