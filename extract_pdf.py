#!/usr/bin/env python3
import pdfplumber
import os

pdf_path = "Manuel de Jeu - TRC25 V3.pdf"

if not os.path.exists(pdf_path):
    print(f"PDF file not found: {pdf_path}")
    exit(1)

try:
    with pdfplumber.open(pdf_path) as pdf:
        print(f"Total pages: {len(pdf.pages)}\n")
        
        # Extract all text
        full_text = ""
        for page_num, page in enumerate(pdf.pages, 1):
            text = page.extract_text()
            if text:
                full_text += f"\n{'='*80}\nPAGE {page_num}\n{'='*80}\n"
                full_text += text
        
        # Save to file
        output_file = "Manuel_TRC25_V3_extracted.txt"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(full_text)
        
        print(f"\n✅ Text extracted successfully!")
        print(f"Output saved to: {output_file}")
        print(f"Total characters: {len(full_text)}")
        
except Exception as e:
    print(f"❌ Error extracting PDF: {e}")
