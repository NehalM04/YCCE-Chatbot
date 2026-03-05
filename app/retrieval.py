from app.embedder import get_embedder
import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()

async def _search(question: str, top_k: int = 6):
    embedder = get_embedder()
    query_embedding = embedder.embed([question])[0]

    db_url = os.getenv("DATABASE_URL", "").replace("postgresql+asyncpg://", "postgresql://")

    conn = await asyncpg.connect(db_url)
    try:
        rows = await conn.fetch("""
            SELECT content, department, source_url,
                   1 - (embedding <=> $1::vector) AS similarity
            FROM documents
            WHERE 1 - (embedding <=> $1::vector) > 0.25
            ORDER BY embedding <=> $1::vector
            LIMIT $2
        """, str(query_embedding), top_k)
        return [(r["content"], r["department"], r["source_url"], r["similarity"]) for r in rows]
    finally:
        await conn.close()

def search_similar(question: str, top_k: int = 6):
    import asyncio
    return asyncio.run(_search(question, top_k))