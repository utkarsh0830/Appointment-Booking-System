import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.database import Base, engine, get_db
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

# Setup Test DB
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:" # Use in-memory SQLite for speed
test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)

async def override_get_db():
    async with TestSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
async def test_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.mark.asyncio
async def test_create_user(test_db):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/users/", json={
            "username": "jdoe", "email": "j@test.com", "role": "client"
        })
    assert response.status_code == 200
    assert response.json()["username"] == "jdoe"

@pytest.mark.asyncio
async def test_security_cancellation(test_db):
    """Test that cancelling without API Key fails"""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.delete("/appointments/1")
    assert response.status_code == 403 # Forbidden