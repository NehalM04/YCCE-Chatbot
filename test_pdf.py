import requests
import pdfplumber
from io import BytesIO
import re

def clean(text: str) -> str:
    original_len = len(text)
    text = re.sub(r"\s+", " ", text)
    # Remove non-printable garbage characters
    text = re.sub(r"[^\x20-\x7E\u0900-\u097F₹%.,;:()\[\]\-–/]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def test_pdf(url: str):
    print(f"Testing PDF: {url}")
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    
    with pdfplumber.open(BytesIO(resp.content)) as pdf:
        print(f"Total pages: {len(pdf.pages)}")
        for i, page in enumerate(pdf.pages[:3]):
            print(f"\n--- Page {i+1} ---")
            raw_text = page.extract_text() or ""
            print(f"Raw text (first 500 chars):\n{raw_text[:500]}")
            cleaned_text = clean(raw_text)
            print(f"\nCleaned text (first 500 chars):\n{cleaned_text[:500]}")
            
            tables = page.extract_tables() or []
            print(f"\nTables found: {len(tables)}")
            if tables:
                print(f"First table (first 2 rows): {tables[0][:2]}")

if __name__ == "__main__":
    import sys
    url = "https://ycce.edu/wp-content/uploads/2025/12/FRA-Fee-Structure-2025-26.pdf"
    if len(sys.argv) > 1:
        url = sys.argv[1]
    test_pdf(url)
