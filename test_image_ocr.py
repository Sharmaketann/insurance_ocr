import os
from pdf2image import convert_from_path
import numpy as np
import cv2
from paddleocr import PaddleOCR

# Test image-based OCR
pdf_path = "20250912114152406940.pdf"

print("Testing image-based OCR...")

# Convert PDF to images
poppler_path = r"C:\poppler-25.12.0\Library\bin"
images = convert_from_path(pdf_path, dpi=500, poppler_path=poppler_path)
print(f"Converted to {len(images)} images")

# Initialize OCR
ocr = PaddleOCR(
    lang='en',
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=True,
    text_det_thresh=0.3,
    text_det_box_thresh=0.3,
    text_det_unclip_ratio=1.8,
)

total_text = ""
for i, image in enumerate(images):
    print(f"Processing page {i+1}")

    # Convert PIL to numpy
    img_array = np.array(image)
    img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)

    # Save original
    cv2.imwrite(f"debug/test_page_{i+1}_original.jpg", img_bgr)

    # Try OCR on original
    results = ocr.ocr(img_bgr)
    text_original = ""
    if results and results[0]:
        for line in results[0]:
            if line and len(line) > 1:
                text, conf = line[1]
                if conf > 0.3:
                    text_original += text + " "

    print(f"  Original: {len(text_original)} chars")

    # Preprocess
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    binary = cv2.adaptiveThreshold(enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY, 11, 2)
    processed = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)

    cv2.imwrite(f"debug/test_page_{i+1}_processed.jpg", processed)

    # Try OCR on processed
    results = ocr.ocr(processed)
    text_processed = ""
    if results and results[0]:
        for line in results[0]:
            if line and len(line) > 1:
                text, conf = line[1]
                if conf > 0.3:
                    text_processed += text + " "

    print(f"  Processed: {len(text_processed)} chars")

    # Choose best
    if len(text_original) > len(text_processed):
        page_text = text_original
        print("  Using original")
    else:
        page_text = text_processed
        print("  Using processed")

    total_text += page_text + "\n\n"

print(f"Total extracted: {len(total_text)} chars")
print("Sample:", total_text[:200])