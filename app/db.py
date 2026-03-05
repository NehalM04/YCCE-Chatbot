import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:root@localhost:5432/chatbot",
)

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session

async def insert_documents(session: AsyncSession, documents: list[dict]):
    from app.models import Document
    try:
        objs = [Document(**doc) for doc in documents]
        session.add_all(objs)
        await session.commit()
        logger.info("Inserted %d documents", len(objs))
    except Exception:
        await session.rollback()
        logger.exception("Failed to insert documents")
        raise