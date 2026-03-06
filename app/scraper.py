import requests
from bs4 import BeautifulSoup
from loguru import logger
import re

def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text

def chunk_text(text: str, words_per_chunk: int = 150) -> list[str]:
    words = text.split()
    chunks = []
    for i in range(0, len(words), words_per_chunk):
        chunks.append(" ".join(words[i:i + words_per_chunk]))
    return chunks

def extract_tables(soup: BeautifulSoup) -> list[str]:
    texts = []
    for table in soup.find_all("table"):
        rows = []
        is_first_row = True
        for tr in table.find_all("tr"):
            cols = [clean_text(td.get_text(separator=" ")) for td in tr.find_all(["td", "th"])]
            if cols:
                # build markdown row
                row_str = "| " + " | ".join(cols) + " |"
                rows.append(row_str)
                # add markdown separator after header
                if is_first_row:
                    sep_str = "| " + " | ".join(["---"] * len(cols)) + " |"
                    rows.append(sep_str)
                    is_first_row = False
        if rows:
            texts.append("\n".join(rows))
    return texts

def parse_department_page(url: str, department: str) -> list[dict]:
    logger.info("Fetching %s", url)
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    body = soup.find("body") or soup
    sections = []
    current = []
    for el in body.find_all(recursive=True):
        if el.name and el.name.startswith("h") and el.name[1:].isdigit():
            if current:
                sections.append(" ".join(current))
                current = []
            current.append(clean_text(el.get_text()))
        elif el.name == "p":
            current.append(clean_text(el.get_text()))
    if current:
        sections.append(" ".join(current))

    sections.extend(extract_tables(soup))

    docs = []
    for sec in sections:
        sec = clean_text(sec)
        if not sec:
            continue
        for ch in chunk_text(sec):
            docs.append({"department": department, "source_url": url, "content": ch})

    logger.info("Parsed %d chunks from %s", len(docs), url)
    return docs