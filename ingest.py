import asyncio
from loguru import logger
from deep_scraper import scrape_all
from app.embedder import get_embedder
from app.db import AsyncSessionLocal, insert_documents
from sqlalchemy import text


async def clear_documents():
    async with AsyncSessionLocal() as session:
        await session.execute(text("DELETE FROM documents"))
        await session.commit()
        logger.info("Cleared all existing documents from DB")


async def async_main():
    logger.info("Starting ingestion (with new links and deep scraper)...")

    # Step 1: Clear old data to ensure consistency
    await clear_documents()

    # Step 2: Scrape everything using the unified scraper
    # This includes all syllabus PDFs, manual info, and department pages
    docs = scrape_all()
    if not docs:
        logger.error("No documents scraped. Aborting.")
        return

    logger.info("Scraped {} total chunks. Starting embedding...", len(docs))

    # Step 3: Embed and store in batches
    embedder = get_embedder()
    batch_size = 32
    inserted = 0

    async with AsyncSessionLocal() as session:
        for i in range(0, len(docs), batch_size):
            batch = docs[i : i + batch_size]
            texts = [d["content"] for d in batch]

            try:
                embeddings = await asyncio.to_thread(embedder.embed, texts)
            except Exception as e:
                logger.error("Embedding failed at batch {}: {}", i, e)
                continue

            for d, emb in zip(batch, embeddings):
                d["embedding"] = emb

            try:
                await insert_documents(session, batch)
                inserted += len(batch)
                logger.info("Progress: {}/{} chunks inserted", inserted, len(docs))
            except Exception as e:
                logger.error("Insert failed at batch {}: {}", i, e)

    logger.info("✅ Ingestion complete! Inserted {} documents.", inserted)


def main():
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
