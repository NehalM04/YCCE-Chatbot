import asyncio
from sqlalchemy import text
from app.db import AsyncSessionLocal
from dotenv import load_dotenv

load_dotenv()

async def check_content(url_pattern: str):
    async with AsyncSessionLocal() as session:
        print(f"\n--- Content for source matching: '{url_pattern}' ---")
        res = await session.execute(text("""
            SELECT department, content 
            FROM documents 
            WHERE source_url LIKE :pattern
        """), {"pattern": f"%{url_pattern}%"})
        rows = res.fetchall()
        for dept, content in rows:
            print(f"\n[{dept}]")
            print("-" * 40)
            print(content)
            print("-" * 40)

if __name__ == "__main__":
    import sys
    pattern = "AIDS"
    if len(sys.argv) > 1:
        pattern = sys.argv[1]
    asyncio.run(check_content(pattern))
