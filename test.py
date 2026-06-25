import pdfplumber

with pdfplumber.open("your_delta_file.pdf") as pdf:
    for i, page in enumerate(pdf.pages[:3]):  # first 3 pages
        print(f"\n=== PAGE {i+1} ===")
        print(repr(page.extract_text()[:2000]))