"""
check_db.py - Run this to inspect what's stored in your database
Usage: python check_db.py
"""

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy import create_engine, text
import os

# Use sync engine for simple check
DATABASE_URL = os.getenv("DATABASE_URL", "").replace("postgresql+asyncpg://", "postgresql+psycopg2://")
engine = create_engine(DATABASE_URL)

with engine.connect() as conn:

    # 1. Total count
    total = conn.execute(text("SELECT COUNT(*) FROM documents")).scalar()
    print(f"\n✅ Total documents in DB: {total}")

    # 2. Count per department
    print("\n📊 Documents per department:")
    rows = conn.execute(text("SELECT department, COUNT(*) as cnt FROM documents GROUP BY department ORDER BY cnt DESC")).fetchall()
    for r in rows:
        print(f"   {r[0]}: {r[1]} chunks")

    # 3. Search for HoD / faculty info
    print("\n🔍 Searching for HoD / faculty info...")
    rows = conn.execute(text("""
        SELECT department, source_url, content
        FROM documents
        WHERE content ILIKE '%head of department%'
           OR content ILIKE '%HoD%'
           OR content ILIKE '%Dr.%'
           OR content ILIKE '%Prof.%'
           OR content ILIKE '%faculty%'
        LIMIT 8
    """)).fetchall()

    if rows:
        for r in rows:
            print(f"\n[{r[0]}] {r[1]}")
            print(r[2][:400])
            print("---")
    else:
        print("   ⚠️  No HoD or faculty info found in database!")
        print("   This info may not exist on the scraped pages.")

    # 4. Show sample chunks per department
    print("\n📄 Sample chunk from each department:")
    depts = conn.execute(text("SELECT DISTINCT department FROM documents")).fetchall()
    for (dept,) in depts:
        row = conn.execute(text(
            "SELECT source_url, content FROM documents WHERE department = :d LIMIT 1"
        ), {"d": dept}).fetchone()
        if row:
            print(f"\n[{dept}] URL: {row[0]}")
            print(row[1][:300])
            print("---")