from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

# Docker/Local Postgres URL. 
# NOTE: Ensure you have a running Postgres instance.
DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/appointment_db"
# DATABASE_URL = "sqlite+aiosqlite:///./appointment.db"

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

# Dependency for routes
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

