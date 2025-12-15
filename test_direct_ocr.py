import os
from paddleocr import PaddleOCR
from parser import parse_insurance_text

# Test direct PDF OCR
pdf_path = "20250912114152406940.pdf"

print("Testing direct PDF OCR...")

ocr = PaddleOCR(lang='en', use_textline_orientation=True)

try:
    result = ocr.predict(pdf_path)
    text = ""
    for page in result:
        for line in page:
            text += line[1][0] + " "

    print(f"Direct OCR extracted: {len(text)} characters")
    print("Sample text:", text[:200])

    if len(text) > 100:
        data = parse_insurance_text(text)
        print("Parsed successfully")
        print(f"Policy: {data.get('policy_details', {}).get('policy_no', 'N/A')}")
    else:
        print("Too little text extracted")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
