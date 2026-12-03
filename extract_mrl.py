import pdfplumber

PDF_PATH = "data/Compendium_MRL.pdf"

with pdfplumber.open(PDF_PATH) as pdf:
    print(f"Total pages: {len(pdf.pages)}\n")
    
    for page_num, page in enumerate(pdf.pages, start=1):
        tables = page.extract_tables()
        for table in tables:
            for row in table:
                if row and any(cell for cell in row if cell):
                    # Look for rows that mention pesticide-related keywords
                    row_text = " ".join(str(c) for c in row if c).lower()
                    if any(word in row_text for word in ["pesticide", "insecticide", "fungicide", "chlor", "cyperm", "imida", "manc", "tomato", "rice", "leafy", "spinach", "vegetable"]):
                        print(f"PAGE {page_num} | COLS:{len(row)} | {row}")