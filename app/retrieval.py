from app.embedder import get_embedder
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def search_similar(question: str, top_k: int = 20):
    embedder = get_embedder()
    query_embedding = embedder.embed([question])[0]

    db_url = os.getenv("DATABASE_URL", "").replace("postgresql+asyncpg://", "postgresql://")

    conn = psycopg2.connect(db_url)
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT content, department, source_url,
                   1 - (embedding <=> %s::vector) AS similarity
            FROM documents
            ORDER BY embedding <=> %s::vector
            LIMIT %s
        """, (str(query_embedding), str(query_embedding), top_k))
        
        rows = cursor.fetchall()
        return [(r[0], r[1], r[2], r[3]) for r in rows]
    except Exception as e:
        print(f"Error in search_similar: {e}")
        return []
    finally:
        conn.close()