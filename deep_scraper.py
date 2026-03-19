"""
deep_scraper.py
Crawls all 4 YCCE sources deeply:
- Follows every internal link found on each department page
- Extracts all text, tables, headings properly
- Downloads and parses the fee PDF
- Returns clean, structured chunks ready for embedding
"""

import requests
import pdfplumber
import re
import time
from io import BytesIO
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from loguru import logger

# ─── Config ───────────────────────────────────────────────────────────────────

DEPARTMENT_SEEDS = {
    "AI & Data Science":  "https://ycce.edu/artificial-intelligence-and-data-science/",
    "Computer Technology": "https://ycce.edu/computer-technology/",
    "Industrial IoT":     "https://ycce.edu/industrial-iot/",
}

SYLLABUS_SEEDS = {
    "Syllabus AIDS": "https://ycce.edu/wp-content/uploads/2025/07/FinaI_1-8-Sem_SoE_Syllab_2022_AIDS_2022-23-onwards.pdf",
    "Syllabus CT":   "https://ycce.edu/wp-content/uploads/2025/07/FinaI_1-8-Sem_SoE_Syllab_2022_CT_2022-23-onwards.pdf",
    "Syllabus CSE-IoT": "https://ycce.edu/wp-content/uploads/2025/07/FinaI_1-8-Sem_SoE_Syllab_2022_CSE_IoT_2022-23-onwards.pdf",
}

ADDITIONAL_INFO_SEEDS = {
    "Contact Details": "https://ycce.edu/contact-us/",
    "Event Details":   "https://ycce.edu/iro-events/",
}

MANUAL_DOC_PATHS = [
    ("Computer Technology Info", "data/comp_tech_department_info.txt"),
    ("Fees Structure", "data/fees_structure.txt"),
]

FEE_PDF_URL = "https://ycce.edu/wp-content/uploads/2025/12/FRA-Fee-Structure-2025-26.pdf"

BASE_DOMAIN = "ycce.edu"
WORDS_PER_CHUNK = 200   # Smaller chunks for better retrieval
REQUEST_DELAY = 0.5   # seconds between requests
MAX_PAGES_PER_DEPT = 30  # Safety cap for noise

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

# ─── Helpers ──────────────────────────────────────────────────────────────────

def clean(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    # Remove non-printable garbage characters (common in scraped PDFs)
    text = re.sub(r"[^\x20-\x7E\u0900-\u097F₹%.,;:()\[\]\-–/]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def chunk_text(text: str, source_url: str, department: str) -> list[dict]:
    words = text.split()
    chunks = []
    for i in range(0, len(words), WORDS_PER_CHUNK):
        chunk = " ".join(words[i: i + WORDS_PER_CHUNK])
        chunk = chunk.strip()
        if len(chunk) < 60:   # skip tiny fragments
            continue
        chunks.append({
            "department": department,
            "source_url": source_url,
            "content": chunk,
        })
    return chunks


def is_internal(url: str) -> bool:
    parsed = urlparse(url)
    return BASE_DOMAIN in parsed.netloc


def is_scrapable(url: str) -> bool:
    """Skip images, css, js, mailto, etc. and ignore common junk PDFs."""
    skip_exts = (".jpg", ".jpeg", ".png", ".gif", ".svg", ".css",
                 ".js", ".ico", ".xml", ".zip", ".rar", ".mp4", ".mp3")
    # Ignore common junk PDFs that clutter the index
    skip_patterns = [
        "NBA-", "AISHE", "Mandatory-Disclosure", "Nirf", 
        "Audit", "Merit_List", "Instructions", "Press-Note"
    ]
    parsed = urlparse(url)
    if parsed.scheme in ("mailto", "tel", "javascript"):
        return False
    path = parsed.path.lower()
    if any(path.endswith(ext) for ext in skip_exts):
        return False
    if any(p.lower() in path for p in skip_patterns):
        return False
    return True


def is_pdf_url(url: str) -> bool:
    return urlparse(url).path.lower().endswith(".pdf")


def get_page(url: str):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        return resp
    except Exception as e:
        logger.warning("Failed to fetch {}: {}", url, e)
        return None

# ─── Table extractor ──────────────────────────────────────────────────────────

def extract_tables_from_soup(soup: BeautifulSoup) -> list[str]:
    tables = []
    for table in soup.find_all("table"):
        rows = []
        for tr in table.find_all("tr"):
            cells = [clean(td.get_text(separator=" "))
                     for td in tr.find_all(["td", "th"])]
            cells = [c for c in cells if c]
            if cells:
                rows.append(" | ".join(cells))
        if rows:
            tables.append("\n".join(rows))
    return tables

# ─── Page text extractor ──────────────────────────────────────────────────────

def extract_text_from_page(soup: BeautifulSoup) -> str:
    # Remove navigation, footer, scripts, styles
    for tag in soup.find_all(["nav", "footer", "script", "style",
                               "header", "noscript", "iframe"]):
        tag.decompose()

    # Try to find main content area
    main = (
        soup.find("main") or
        soup.find("div", class_=re.compile(r"content|entry|post|main|body", re.I)) or
        soup.find("article") or
        soup.find("body")
    )

    sections = []
    current = []

    for el in (main or soup).find_all(True, recursive=True):
        if el.name in ("h1", "h2", "h3", "h4", "h5", "h6"):
            if current:
                sections.append(" ".join(current))
                current = []
            heading = clean(el.get_text())
            if heading:
                current.append(f"[{heading}]")  # mark headings clearly
        elif el.name == "p":
            t = clean(el.get_text())
            if t and len(t) > 20:
                current.append(t)
        elif el.name == "li":
            t = clean(el.get_text())
            if t and len(t) > 10:
                current.append("• " + t)

    if current:
        sections.append(" ".join(current))

    # Also get tables as text
    tables = extract_tables_from_soup(soup)
    sections.extend(tables)

    return "\n\n".join(sections)

# ─── Link collector ───────────────────────────────────────────────────────────

def collect_links(soup: BeautifulSoup, base_url: str) -> list[str]:
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        full = urljoin(base_url, href)
        full = full.split("#")[0]  # remove fragments
        if full and is_internal(full) and is_scrapable(full):
            links.append(full)
    return list(set(links))

# ─── PDF parser ───────────────────────────────────────────────────────────────

def parse_pdf(url: str, department: str) -> list[dict]:
    logger.info("Downloading PDF: {}", url)
    resp = get_page(url)
    if not resp:
        return []

    all_texts = []
    try:
        with pdfplumber.open(BytesIO(resp.content)) as pdf:
            logger.info("  PDF loaded: {} pages", len(pdf.pages))
            for page in pdf.pages:
                # Extract raw text
                txt = page.extract_text() or ""
                if txt.strip():
                    all_texts.append(clean(txt))

                # Extract tables as text
                try:
                    tables = page.extract_tables() or []
                    for table in tables:
                        if not table: continue
                        rows = []
                        for row in table:
                            if not row: continue
                            cells = [clean(str(c)) for c in row if c is not None]
                            if cells:
                                rows.append(" | ".join(cells))
                        if rows:
                            all_texts.append("\n".join(rows))
                except Exception:
                    pass

        full_text = "\n\n".join(all_texts)
        if not full_text.strip():
            logger.warning("  No text extracted from PDF: {}", url)
            return []
            
        docs = chunk_text(full_text, url, department)
        logger.info("  PDF parsed: {} chunks from {}", len(docs), url)
        return docs
    except Exception as e:
        logger.error("PDF parse error: {}", e)

    return []


# ─── Local File Parser ──────────────────────────────────────────────────────────

def parse_local_file(file_path: str, department: str) -> list[dict]:
    import os
    if not os.path.exists(file_path):
        logger.warning("Local file not found: {}", file_path)
        return []
    
    logger.info("Parsing local file: {}", file_path)
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
            if text.strip():
                docs = chunk_text(text, f"file://{file_path}", department)
                logger.info("  → {} chunks extracted from local file", len(docs))
                return docs
    except Exception as e:
        logger.error("Failed to parse local file {}: {}", file_path, e)
    
    return []


# ─── Department crawler ───────────────────────────────────────────────────────

def crawl_department(seed_url: str, department: str) -> list[dict]:
    visited = set()
    to_visit = [seed_url]
    all_docs = []
    pdf_urls = []

    logger.info("=== Crawling department: {} ===", department)

    while to_visit and len(visited) < MAX_PAGES_PER_DEPT:
        url = to_visit.pop(0)
        if url in visited:
            continue
        visited.add(url)

        # Handle PDFs found during crawl
        if is_pdf_url(url):
            pdf_urls.append(url)
            continue

        logger.info("Scraping [{}/{}]: {}", len(visited), MAX_PAGES_PER_DEPT, url)
        resp = get_page(url)
        if not resp:
            continue

        # Check content type
        content_type = resp.headers.get("Content-Type", "")
        if "html" not in content_type:
            continue

        soup = BeautifulSoup(resp.text, "html.parser")

        # Extract text
        text = extract_text_from_page(soup)
        if text.strip():
            chunks = chunk_text(text, url, department)
            all_docs.extend(chunks)
            logger.info("  → {} chunks extracted", len(chunks))

        # Collect new links from this page
        new_links = collect_links(soup, url)
        for link in new_links:
            if link not in visited and link not in to_visit:
                # Only follow links that are on the same dept subdomain/path
                # or are department-relevant pages
                to_visit.append(link)

        time.sleep(REQUEST_DELAY)

    # Parse any PDFs found during crawl
    for pdf_url in pdf_urls:
        all_docs.extend(parse_pdf(pdf_url, department))

    logger.info("Department '{}' done: {} total chunks from {} pages",
                department, len(all_docs), len(visited))
    return all_docs


# ─── Main entry point ─────────────────────────────────────────────────────────

def scrape_all() -> list[dict]:
    all_docs = []

    # 1. Crawl each department
    for dept_name, seed_url in DEPARTMENT_SEEDS.items():
        try:
            docs = crawl_department(seed_url, dept_name)
            all_docs.extend(docs)
        except Exception as e:
            logger.error("Failed crawling {}: {}", dept_name, e)

    # 2. Parse Syllabus PDFs
    for syllabus_name, pdf_url in SYLLABUS_SEEDS.items():
        try:
            docs = parse_pdf(pdf_url, syllabus_name)
            all_docs.extend(docs)
        except Exception as e:
            logger.error("Failed parsing syllabus {}: {}", syllabus_name, e)

    # 3. Parse Additional Info Pages (HTML)
    for info_name, url in ADDITIONAL_INFO_SEEDS.items():
        try:
            logger.info("Scraping info page: {}", url)
            resp = get_page(url)
            if resp and "html" in resp.headers.get("Content-Type", ""):
                soup = BeautifulSoup(resp.text, "html.parser")
                text = extract_text_from_page(soup)
                if text.strip():
                    chunks = chunk_text(text, url, info_name)
                    all_docs.extend(chunks)
                    logger.info("  → {} chunks extracted from {}", len(chunks), info_name)
        except Exception as e:
            logger.error("Failed scraping info page {}: {}", info_name, e)

    # 4. Parse manual documents
    for dept_name, path in MANUAL_DOC_PATHS:
        try:
            docs = parse_local_file(path, dept_name)
            all_docs.extend(docs)
        except Exception as e:
            logger.error("Failed parsing manual doc {}: {}", dept_name, e)

    # 5. Parse fee PDF
    try:
        fee_docs = parse_pdf(FEE_PDF_URL, "Fees")
        all_docs.extend(fee_docs)
    except Exception as e:
        logger.error("Failed parsing fee PDF: {}", e)

    logger.info("TOTAL docs collected: {}", len(all_docs))
    return all_docs


if __name__ == "__main__":
    docs = scrape_all()
    print(f"\nTotal chunks ready for ingestion: {len(docs)}")
    # Preview
    for d in docs[:3]:
        print(f"\n[{d['department']}] {d['source_url']}")
        print(d['content'][:200])