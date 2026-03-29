import pandas as pd
import PyPDF2
import os
import sys

output_file = '/Users/prakashmanusha/Documents/fyp project/MODEL/analysis_result.txt'
# Redirect stdout to file
sys.stdout = open(output_file, 'w')

pdf_path = '/Users/prakashmanusha/Documents/fyp project/PROPOSAL/P.Manusha 20222425 _ w1992942.pdf'
excel_path = '/Users/prakashmanusha/Documents/fyp project/MODEL/Prakash.xlsx'

print("--- EXCEL FILE ANALYSIS ---")
try:
    xl = pd.ExcelFile(excel_path)
    print(f"Sheet names: {xl.sheet_names}")
    for sheet in xl.sheet_names:
        print(f"\nSheet: {sheet}")
        df = xl.parse(sheet)
        print(f"Columns: {list(df.columns)}")
        print(df.head(3))
except Exception as e:
    print(f"Error reading Excel: {e}")

print("\n--- PDF PROPOSAL ANALYSIS (First 5 Pages) ---")
try:
    with open(pdf_path, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        text = ""
        # Read first 5 pages to get the gist/requirements
        for i in range(min(5, len(reader.pages))):
            page_text = reader.pages[i].extract_text()
            if page_text:
                text += page_text + "\n"
        print(text)
except Exception as e:
    print(f"Error reading PDF: {e}")
