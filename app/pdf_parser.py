import requests
import pdfplumber
from io import BytesIO
from loguru import logger
from app.scraper import chunk_text, clean_text

def parse_fee_pdf(url: str) -> list[dict]:
    logger.info("Downloading PDF: %s", url)
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    pdf_bytes = BytesIO(resp.content)

    texts = []
    with pdfplumber.open(pdf_bytes) as pdf:
        for page in pdf.pages:
            txt = page.extract_text() or ""
            if txt.strip():
                texts.append(clean_text(txt))
            try:
                for table in page.extract_tables():
                    rows = [" | ".join([cell or "" for cell in r]) for r in table]
                    texts.append("\n".join(rows))
            except Exception:
                pass

    all_text = "\n\n".join(texts)
    chunks = chunk_text(all_text)
    docs = [{"department": "fees", "source_url": url, "content": ch} for ch in chunks]
    logger.info("Parsed %d chunks from PDF", len(docs))
    return docs