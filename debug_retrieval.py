import os
import asyncio
from app.retrieval import search_similar
from dotenv import load_dotenv

load_dotenv()

def debug_query(query: str):
    print(f"\n--- Searching for: '{query}' ---")
    results = search_similar(query, top_k=10)
    
    if not results:
        print("No results found.")
        return

    for i, (content, dept, url, score) in enumerate(results, 1):
        print(f"\n[{i}] Score: {score:.4f} | Dept: {dept}")
        print(f"URL: {url}")
        print(f"Content: {content[:300]}...")

if __name__ == "__main__":
    import sys
    q = "fee structure"
    if len(sys.argv) > 1:
        q = " ".join(sys.argv[1:])
    debug_query(q)
