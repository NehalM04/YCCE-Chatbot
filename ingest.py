import asyncio
import os
from loguru import logger

from app.scraper import parse_department_page
from app.pdf_parser import parse_fee_pdf
from app.embedder import get_embedder
from app.db import AsyncSessionLocal, insert_documents


DEPARTMENTS = {
    "Industrial IoT": "https://ycce.edu/industrial-iot/",
    "AI & Data Science": "https://ycce.edu/artificial-intelligence-and-data-science/",
    "Computer Technology": "https://ycce.edu/computer-technology/",
}

FEE_PDF = "https://ycce.edu/wp-content/uploads/2025/12/FRA-Fee-Structure-2025-26.pdf"


async def async_main():
    # collect docs
    docs = []
    for dept_name, url in DEPARTMENTS.items():
        try:
            docs.extend(parse_department_page(url, dept_name))
        except Exception:
            logger.exception("Failed to scrape %s", url)

    # PDF
    try:
        docs.extend(parse_fee_pdf(FEE_PDF))
    except Exception:
        logger.exception("Failed to parse PDF %s", FEE_PDF)

    if not docs:
        logger.warning("No documents extracted; aborting ingest")
        return

    # embed in batches
    embedder = get_embedder()

    batch_size = 64
    inserted = 0
    # create a session and insert with embedding
    async with AsyncSessionLocal() as session:
        for i in range(0, len(docs), batch_size):
            batch = docs[i : i + batch_size]
            texts = [d["content"] for d in batch]
            try:
                # run embedding in thread to avoid blocking event loop
                embeddings = await asyncio.to_thread(embedder.embed, texts)
            except Exception:
                logger.exception("Embedding failed for batch starting at %d", i)
                continue

            # attach embeddings
            for d, emb in zip(batch, embeddings):
                d["embedding"] = emb

            try:
                await insert_documents(session, batch)
                inserted += len(batch)
            except Exception:
                logger.exception("Failed to store batch starting at %d", i)

    logger.info("Ingestion complete. Inserted %d documents.", inserted)


def main():
    logger.add(lambda msg: print(msg, end=""))
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
