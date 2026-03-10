import asyncio
from sqlalchemy import text
from app.db import AsyncSessionLocal

async def count_docs():
    async with AsyncSessionLocal() as session:
        res = await session.execute(text("SELECT COUNT(*) FROM documents"))
        count = res.scalar()
        print(f"Total documents in database: {count}")

if __name__ == "__main__":
    asyncio.run(count_docs())
