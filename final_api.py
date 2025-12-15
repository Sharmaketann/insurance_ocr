#!/usr/bin/env python3
"""
Insurance OCR API using Tesseract - Converts PDF to images first for better OCR
This works best for scanned/image-based PDFs
"""

import os
import json
from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from pdf2image import convert_from_path
import numpy as np
import cv2
import pytesseract

from parser import parse_insurance_text

app = FastAPI(title="Image-Based Insurance OCR API")

os.makedirs("uploads", exist_ok=True)
os.makedirs("results", exist_ok=True)
os.makedirs("debug", exist_ok=True)

ocr_engine = None

def init_ocr():
    global ocr_engine
    if ocr_engine is None:
        print("Initializing Tesseract OCR...")
        # Configure Tesseract path if needed
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        ocr_engine = True  # Just a flag that OCR is initialized
        print("✅ OCR ready")
    return ocr_engine


def pdf_to_images(pdf_path: str, dpi: int = 500):
    """Convert PDF to images using Poppler."""
    poppler_path = r"C:\poppler-25.12.0\Library\bin"  # Your exact path
    
    print(f"📄 Converting PDF to images (DPI={dpi})...")
    images = convert_from_path(pdf_path, dpi=dpi, poppler_path=poppler_path)
    print(f"✅ Converted to {len(images)} images")
    return images


def preprocess_image(image):
    """Preprocess image for better OCR."""
    # Convert PIL to numpy array
    img_array = np.array(image)

    # Convert to grayscale
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

    # Enhance contrast with CLAHE (very effective for faint text)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)

    # Apply adaptive thresholding (better for documents with varying lighting)
    binary = cv2.adaptiveThreshold(enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                  cv2.THRESH_BINARY, 11, 2)

    # Convert back to BGR format expected by PaddleOCR
    processed = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)

    return processed


def extract_text_from_pdf_direct(ocr, pdf_path):
    """Try direct PDF OCR extraction using Tesseract."""
    try:
        print("🔄 Trying direct PDF OCR...")
        # Use pytesseract to extract text directly from PDF
        text = pytesseract.image_to_string(pdf_path)
        print(f"     Direct OCR extracted: {len(text)} chars")
        return text.strip()
    except Exception as e:
        print(f"     Direct OCR failed: {e}")
        return ""


def extract_text_from_image(ocr, image, preprocess=True, page_num=1):
    try:
        # Debug: Save original image
        debug_original = f"debug/page_{page_num}_original.jpg"
        img_array = np.array(image)
        cv2.imwrite(debug_original, cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR))

        if preprocess:
            # Convert PIL to numpy array
            img_array = np.array(image)
            # Convert to grayscale
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            # Enhance contrast with CLAHE
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(gray)
            # Apply adaptive thresholding
            binary = cv2.adaptiveThreshold(enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                           cv2.THRESH_BINARY, 11, 2)
            # Convert back to RGB for Tesseract
            processed = cv2.cvtColor(binary, cv2.COLOR_GRAY2RGB)
        else:
            processed = np.array(image)

        cv2.imwrite(f"debug/page_{page_num}_processed.jpg", cv2.cvtColor(processed, cv2.COLOR_RGB2BGR))

        # Run Tesseract OCR
        extracted_text = pytesseract.image_to_string(processed)

        return extracted_text.strip()

    except Exception as e:
        print(f"Error in OCR extraction: {e}")
        import traceback
        traceback.print_exc()
        return ""
@app.get("/")
def home():
    return {
        "api": "Insurance OCR API (Tesseract)",
        "method": "PDF → Images → Tesseract OCR",
        "upload": "POST /upload"
    }


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    """Upload and process insurance PDF."""
    
    if not file.filename.lower().endswith('.pdf'):
        return JSONResponse(
            content={"error": "Only PDF files allowed"},
            status_code=400
        )
    
    pdf_path = f"uploads/{file.filename}"
    with open(pdf_path, "wb") as f:
        f.write(await file.read())
    
    print(f"\n{'='*60}")
    print(f"Processing: {file.filename}")
    print(f"{'='*60}")
    
    try:
        # Initialize OCR
        ocr = init_ocr()

        # Try direct PDF OCR first
        direct_text = extract_text_from_pdf_direct(ocr, pdf_path)
        images = None  # Initialize

        if len(direct_text) > 500:  # If direct OCR extracted enough text, use it
            print("✅ Using direct PDF OCR")
            all_text = direct_text
            extraction_stats = [{"method": "direct_pdf", "characters": len(all_text)}]
            pages_count = 1  # Assume 1 for direct
        else:
            print("🔄 Direct OCR insufficient, falling back to image processing...")

            # Convert PDF to images
            images = pdf_to_images(pdf_path, dpi=500)

            # Extract text from each page
            all_text = ""
            extraction_stats = []
            pages_count = len(images)

            for page_num, image in enumerate(images, 1):
                print(f"\n📄 Page {page_num}/{len(images)}")

                # Try with preprocessing
                print("  🔄 Trying with preprocessing...")
                text_preprocessed = extract_text_from_image(ocr, image, preprocess=True, page_num=page_num)
                print(f"     Extracted: {len(text_preprocessed)} chars")

                # Try without preprocessing
                print("  🔄 Trying without preprocessing...")
                text_raw = extract_text_from_image(ocr, image, preprocess=False, page_num=page_num)
                print(f"     Extracted: {len(text_raw)} chars")

                # Use best result
                if len(text_preprocessed) > len(text_raw):
                    page_text = text_preprocessed
                    method = "preprocessed"
                else:
                    page_text = text_raw
                    method = "raw"

                print(f"  ✅ Using {method}: {len(page_text)} chars")

                all_text += page_text + "\n\n"
                extraction_stats.append({
                    "page": page_num,
                    "method": method,
                    "characters": len(page_text)
                })
        
        all_text = all_text.strip()
        
        print(f"\n{'='*60}")
        print(f"📊 EXTRACTION SUMMARY")
        print(f"{'='*60}")
        print(f"Total pages: {pages_count}")
        print(f"Total characters: {len(all_text)}")
        print(f"Average per page: {len(all_text) // pages_count if pages_count > 0 else 0}")

        # Save extracted text for debugging
        debug_file = f"debug/extracted_{datetime.now():%Y%m%d_%H%M%S}.txt"
        with open(debug_file, "w", encoding="utf-8") as f:
            f.write(f"=== OCR Extraction Results ===\n")
            f.write(f"File: {file.filename}\n")
            f.write(f"Pages: {pages_count}\n")
            f.write(f"Total Characters: {len(all_text)}\n\n")
            f.write("=== Extracted Text ===\n\n")
            f.write(all_text)
        
        print(f"💾 Saved debug text to: {debug_file}")
        
        # Check if we have enough text
        if len(all_text) < 100:
            print("\n⚠️ WARNING: Very little text extracted!")
            print("Preview of extracted text:")
            print("-" * 60)
            print(all_text[:500])
            print("-" * 60)
            
            return {
                "status": "WARNING",
                "message": "Very little text extracted. PDF might be encrypted or have poor quality.",
                "characters_extracted": len(all_text),
                "pages_processed": pages_count,
                "debug_file": debug_file,
                "text_preview": all_text[:500],
                "extraction_stats": extraction_stats,
                "recommendation": "Try: 1) Higher DPI, 2) Different PDF, 3) Manual text extraction"
            }
        
        # Parse the text
        print("\n🔍 Parsing insurance data...")
        parsed_data = parse_insurance_text(all_text)
        
        # Save parsed result
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_filename = f"RESULT_{timestamp}_{Path(file.filename).stem}.json"
        json_path = f"results/{json_filename}"
        
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(parsed_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Saved parsed data to: {json_path}")
        
        # Create summary
        summary = {
            "insurance_company": parsed_data.get("insurance_company", "--"),
            "policy_number": parsed_data.get("policy_details", {}).get("policy_no", "--"),
            "insured_name": parsed_data.get("insured_person", {}).get("name", "--"),
            "vehicle_number": parsed_data.get("vehicle_details", {}).get("vehicle_registration_no", "--"),
            "vehicle_make_model": f"{parsed_data.get('vehicle_details', {}).get('make', '--')} {parsed_data.get('vehicle_details', {}).get('model_variant', '--')}",
            "idv": parsed_data.get("vehicle_idv", [{}])[0].get("total_idv", "--"),
            "premium": parsed_data.get("premium_details", {}).get("final_premium", "--"),
        }
        
        print("\n✅ PROCESSING COMPLETE!")
        print(f"Company: {summary['insurance_company']}")
        print(f"Policy: {summary['policy_number']}")
        print(f"Vehicle: {summary['vehicle_number']}")
        
        return {
            "status": "SUCCESS",
            "summary": summary,
            "extraction_stats": {
                "pages_processed": pages_count,
                "characters_extracted": len(all_text),
                "average_per_page": len(all_text) // pages_count if pages_count > 0 else 0,
                "page_details": extraction_stats
            },
            "files": {
                "parsed_json": json_path,
                "debug_text": debug_file
            },
            "full_data": parsed_data
        }
        
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"\n❌ ERROR: {e}")
        print(error_trace)
        
        return JSONResponse(
            content={
                "status": "ERROR",
                "error": str(e),
                "traceback": error_trace,
                "file": file.filename
            },
            status_code=500
        )
    
    finally:
        # Cleanup
        try:
            os.remove(pdf_path)
            print(f"🧹 Cleaned up: {pdf_path}")
        except:
            pass


if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("🚀 Insurance OCR API (Tesseract)")
    print("="*60)
    print("Method: PDF → Images → Tesseract OCR")
    print("Best for: Scanned/Image-based PDFs")
    print("\n📍 Upload: POST http://localhost:8000/upload")
    print("="*60 + "\n")

    uvicorn.run(app, host="0.0.0.0", port=8000)
