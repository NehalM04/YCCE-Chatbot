import requests
import pdfplumber
from io import BytesIO

url = "https://ycce.edu/wp-content/uploads/2025/12/FRA-Fee-Structure-2025-26.pdf"
resp = requests.get(url, timeout=30)
resp.raise_for_status()

with pdfplumber.open(BytesIO(resp.content)) as pdf:
    for page in pdf.pages:
        texts = []
        try:
            for table in page.extract_tables():
                rows = []
                is_first_row = True
                for r in table:
                    cols = [cell.replace("\n", " ").strip() if cell else "" for cell in r]
                    row_str = "| " + " | ".join(cols) + " |"
                    rows.append(row_str)
                    if is_first_row:
                        sep_str = "| " + " | ".join(["---"] * len(cols)) + " |"
                        rows.append(sep_str)
                        is_first_row = False
                texts.append("\n".join(rows))
        except Exception as e:
            print("Error parsing tables:", e)
        print("--- PAGE TABLES ---")
        print("\n\n".join(texts))
