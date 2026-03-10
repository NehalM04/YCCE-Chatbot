import asyncio
from sqlalchemy import text
from app.db import AsyncSessionLocal
from dotenv import load_dotenv

load_dotenv()

async def list_sources():
    async with AsyncSessionLocal() as session:
        print("\n--- Document Counts per Source ---")
        res = await session.execute(text("""
            SELECT department, source_url, COUNT(*) as count 
            FROM documents 
            GROUP BY department, source_url 
            ORDER BY count DESC
        """))
        for dept, url, count in res.fetchall():
            print(f"[{count:4d}] {dept:25s} | {url}")

if __name__ == "__main__":
    asyncio.run(list_sources())
