import requests
import pdfplumber
from io import BytesIO

def debug_pdf_page(url: str, page_num: int):
    print(f"Testing PDF Page {page_num}: {url}")
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    
    with pdfplumber.open(BytesIO(resp.content)) as pdf:
        if page_num > len(pdf.pages):
            print(f"Only {len(pdf.pages)} pages available.")
            return
            
        page = pdf.pages[page_num - 1]
        print(f"\n--- RAW TEXT ---")
        raw_text = page.extract_text()
        print(repr(raw_text))
        
        print(f"\n--- TABLES ---")
        tables = page.extract_tables()
        print(tables)

if __name__ == "__main__":
    url = "https://ycce.edu/wp-content/uploads/2025/07/FinaI_1-8-Sem_SoE_Syllab_2022_AIDS_2022-23-onwards.pdf"
    debug_pdf_page(url, 10)
