import asyncio
from sqlalchemy import text
from app.db import AsyncSessionLocal
from dotenv import load_dotenv

load_dotenv()

async def check_url(url_pattern: str):
    async with AsyncSessionLocal() as session:
        print(f"\n--- Searching for source URLs matching: '{url_pattern}' ---")
        res = await session.execute(text("""
            SELECT department, source_url, COUNT(*) as count 
            FROM documents 
            WHERE source_url LIKE :pattern
            GROUP BY department, source_url
        """), {"pattern": f"%{url_pattern}%"})
        rows = res.fetchall()
        if not rows:
            print("No matching URLs found.")
        for dept, url, count in rows:
            print(f"[{count:4d}] {dept:25s} | {url}")

if __name__ == "__main__":
    import sys
    pattern = "Fee"
    if len(sys.argv) > 1:
        pattern = sys.argv[1]
    asyncio.run(check_url(pattern))
