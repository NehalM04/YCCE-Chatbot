import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
db_url = os.getenv('DATABASE_URL', '').replace('postgresql+asyncpg://', 'postgresql://')
conn = psycopg2.connect(db_url)
cur = conn.cursor()

cur.execute("SELECT content FROM documents WHERE source_url LIKE '%Fee-Structure%';")
rows = cur.fetchall()

with open('fees_content_utf8.txt', 'w', encoding='utf-8') as f:
    f.write(f"Found {len(rows)} chunks.\n")
    for i, r in enumerate(rows):
        f.write(f"\n--- Chunk {i} ---\n")
        f.write(r[0][:500] + "\n")

conn.close()
