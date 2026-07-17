import sys
from unittest.mock import MagicMock
import pytest
import fakeredis
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import text

# 1. CRITICAL: Initialize Fake Redis BEFORE importing any application code
fake_redis_instance = fakeredis.FakeAsyncRedis(decode_responses=True)

# 2. Patch the redis package class methods directly at the module boundary
import redis.asyncio
redis.asyncio.Redis.from_url = MagicMock(return_value=fake_redis_instance)

# Now it is completely safe to import our code; it will automatically inherit the fake instance
from app.main import app
import app.core.database as db_module
from app.main import rate_limiter

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestingSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False, class_=AsyncSession)

@pytest.fixture(scope="session", autouse=True)
async def setup_test_db():
    async with test_engine.begin() as conn:
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                hashed_password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))
    yield
    async with test_engine.begin() as conn:
        await conn.execute(text("DROP TABLE IF EXISTS users;"))

@pytest.fixture
async def db_session() -> AsyncSession:
    async with TestingSessionLocal() as session:
        yield session
        await session.execute(text("DELETE FROM users;"))
        await session.commit()

@pytest.fixture(autouse=True)
async def clear_redis():
    """Flushes the global in-memory fake cache safely between tests."""
    await fake_redis_instance.flushdb()
    yield
    await fake_redis_instance.flushdb()

@pytest.fixture
def client(db_session: AsyncSession) -> TestClient:
    """Overwrites dependencies safely for testing."""
    async def _override_get_db():
        yield db_session

    app.dependency_overrides[db_module.get_db] = _override_get_db
    
    # Force synchronization across your core domains explicitly
    db_module.redis_client = fake_redis_instance
    rate_limiter.redis = fake_redis_instance

    with TestClient(app) as test_client:
        yield test_client
        
    app.dependency_overrides.clear()
