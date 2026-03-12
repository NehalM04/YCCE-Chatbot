import psycopg2
import os
from dotenv import load_dotenv
from app.embedder import get_embedder

def check_score(query: str, chunk_substring: str):
    load_dotenv()
    embedder = get_embedder()
    query_emb = embedder.embed([query])[0]
    
    db_url = os.getenv("DATABASE_URL", "").replace("postgresql+asyncpg://", "postgresql://")
    conn = psycopg2.connect(db_url)
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT content, 1 - (embedding <=> %s::vector) AS similarity, source_url
            FROM documents
            WHERE content LIKE %s
        """, (str(query_emb), f"%{chunk_substring}%"))
        rows = cur.fetchall()
        print(f"Query: '{query}'")
        print(f"Searching for chunk containing: '{chunk_substring}'")
        print(f"Found {len(rows)} matches:\n")
        for content, sim, url in rows:
            print(f"Score: {sim:.4f} | URL: {url}")
            print(f"Snippet: {content[:100]}...")
            print("-" * 20)
    finally:
        conn.close()

if __name__ == "__main__":
    import sys
    q = sys.argv[1] if len(sys.argv) > 1 else "HOD of CT department"
    sub = sys.argv[2] if len(sys.argv) > 2 else "Kavita R. Singh"
    check_score(q, sub)
