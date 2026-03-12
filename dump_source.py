import psycopg2
import os
from dotenv import load_dotenv

def dump_source(substring: str):
    load_dotenv()
    db_url = os.getenv("DATABASE_URL", "").replace("postgresql+asyncpg://", "postgresql://")
    conn = psycopg2.connect(db_url)
    try:
        cur = conn.cursor()
        cur.execute("SELECT content, source_url FROM documents WHERE source_url LIKE %s", (f"%{substring}%",))
        rows = cur.fetchall()
        print(f"Found {len(rows)} chunks matching '{substring}':\n")
        for i, (content, url) in enumerate(rows):
            print(f"--- Chunk {i+1} [{url}] ---")
            print(content)
            print("-" * 40)
    finally:
        conn.close()

if __name__ == "__main__":
    import sys
    sub = sys.argv[1] if len(sys.argv) > 1 else "FRA-Fee-Structure"
    dump_source(sub)
