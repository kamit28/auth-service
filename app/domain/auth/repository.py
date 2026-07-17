from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from redis.asyncio import Redis

class AuthRepository:
    def __init__(self, db: AsyncSession, redis: Redis):
        self.db = db
        self.redis = redis

    async def get_user_by_email(self, email: str):
        result = await self.db.execute(
            text("SELECT id, email, hashed_password FROM users WHERE email = :email"),
            {"email": email}
        )
        return result.fetchone()

    async def create_user(self, email: str, hashed_pass: str) -> None:
        await self.db.execute(
            text("INSERT INTO users (email, hashed_password) VALUES (:email, :password)"),
            {"email": email, "password": hashed_pass}
        )
        await self.db.commit()

    async def blacklist_token(self, token: str, ttl: int) -> None:
        await self.redis.setex(f"blacklist:{token}", ttl, "true")
