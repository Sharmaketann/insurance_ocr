#!/usr/bin/env python3
"""
Production Insurance OCR API
✅ Converts PDF to images for accurate OCR
✅ Supports all major Indian insurance companies
✅ Returns structured JSON data
"""

import os
import json
import numpy as np
from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pdf2image import convert_from_path
from paddleocr import PaddleOCR

from parser import parse_insurance_text

# Initialize FastAPI
app = FastAPI(
    title="Insurance Document OCR API",
    description="Extract structured data from insurance policy PDFs",
    version="1.0.0"
)

# Create directories
Path("uploads").mkdir(exist_ok=True)
Path("results").mkdir(exist_ok=True)
Path("debug").mkdir(exist_ok=True)

# Global OCR engine
ocr_engine = None


def get_ocr():
    """Initialize OCR engine (lazy loading)."""
    global ocr_engine
    if ocr_engine is None:
        print("🔄 Initializing PaddleOCR...")
        ocr_engine = PaddleOCR(
            use_textline_orientation=True,
            lang='en'
        )
        print("✅ PaddleOCR ready")
    return ocr_engine


def pdf_to_images(pdf_path: str, dpi: int = 200):
    """Convert PDF to images using Poppler."""
    poppler_path = r"C:\poppler-25.12.0\Library\bin"  # Your exact path
    
    print(f"📄 Converting PDF to images (DPI={dpi})...")
    images = convert_from_path(pdf_path, dpi=dpi, poppler_path=poppler_path)
    print(f"✅ Converted to {len(images)} images")
    return images

def extract_text_from_image(ocr, image) -> str:
    """Extract text from a single image."""
    # Convert PIL image to numpy array
    img_array = np.array(image)
    
    # Run OCR
    result = ocr.ocr(img_array)
    
    text = ""
    if result and result[0]:
        for line in result[0]:
            if line and isinstance(line, (list, tuple)) and len(line) >= 2:
                if isinstance(line[1], (list, tuple)) and len(line[1]) >= 1:
                    text_content = str(line[1][0])
                    confidence = line[1][1] if len(line[1]) > 1 else 1.0
                    
                    # Only include text with good confidence
                    if confidence > 0.4:
                        text += text_content + " "
    
    return text


@app.get("/")
def home():
    """API home endpoint."""
    return {
        "service": "Insurance Document OCR API",
        "version": "1.0.0",
        "status": "running",
        "supported_insurers": [
            "Go Digit", "Royal Sundaram", "HDFC ERGO", "TATA AIG",
            "SBI General", "Kotak Mahindra", "ICICI Lombard", "Bajaj Allianz",
            "National Insurance", "United India", "IFFCO-TOKIO",
            "Shriram General", "Universal Sompo"
        ],
        "endpoints": {
            "upload": "POST /upload - Upload insurance PDF",
            "health": "GET /health - Check API status"
        }
    }


@app.get("/health")
def health():
    """Health check endpoint."""
    try:
        ocr = get_ocr()
        return {
            "status": "healthy",
            "ocr_engine": "ready",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "ocr_engine": f"error: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }


@app.post("/upload")
async def upload_insurance_pdf(file: UploadFile = File(...)):
    """
    Upload insurance policy PDF for OCR and data extraction.
    
    Returns structured JSON with all policy details.
    """
    
    # Validate file
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )
    
    # Save uploaded file
    pdf_path = f"uploads/{file.filename}"
    try:
        content = await file.read()
        with open(pdf_path, "wb") as f:
            f.write(content)
        print(f"\n{'='*70}")
        print(f"📥 Processing: {file.filename}")
        print(f"{'='*70}")
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save file: {str(e)}"
        )
    
    try:
        # Initialize OCR
        ocr = get_ocr()
        
        # Step 1: Convert PDF to images
        images = pdf_to_images(pdf_path, dpi=200)
        
        # Step 2: Extract text from each image
        all_text = ""
        page_stats = []
        
        for page_num, image in enumerate(images, 1):
            print(f"\n📄 Page {page_num}/{len(images)}")
            
            page_text = extract_text_from_image(ocr, image)
            
            print(f"   ✅ Extracted {len(page_text)} characters")
            
            all_text += page_text + "\n\n"
            page_stats.append({
                "page": page_num,
                "characters": len(page_text)
            })
        
        all_text = all_text.strip()
        
        print(f"\n📊 Total: {len(all_text)} characters from {len(images)} pages")
        
        # Save extracted text for debugging
        debug_file = f"debug/extracted_{datetime.now():%Y%m%d_%H%M%S}.txt"
        with open(debug_file, "w", encoding="utf-8") as f:
            f.write(f"=== OCR Extraction ===\n")
            f.write(f"File: {file.filename}\n")
            f.write(f"Pages: {len(images)}\n")
            f.write(f"Characters: {len(all_text)}\n\n")
            f.write("=== Text ===\n\n")
            f.write(all_text)
        
        print(f"💾 Debug text saved: {debug_file}")
        
        # Step 3: Parse the extracted text
        print("\n🔍 Parsing insurance data...")
        parsed_data = parse_insurance_text(all_text)
        
        # Step 4: Save parsed JSON
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_filename = f"RESULT_{timestamp}_{Path(file.filename).stem}.json"
        json_path = f"results/{json_filename}"
        
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(parsed_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Parsed data saved: {json_path}")
        
        # Step 5: Create summary
        summary = {
            "insurance_company": parsed_data.get("insurance_company", "--"),
            "policy_number": parsed_data.get("policy_details", {}).get("policy_no", "--"),
            "insured_name": parsed_data.get("insured_person", {}).get("name", "--"),
            "vehicle_number": parsed_data.get("vehicle_details", {}).get("vehicle_registration_no", "--"),
            "vehicle_make_model": f"{parsed_data.get('vehicle_details', {}).get('make', '--')} {parsed_data.get('vehicle_details', {}).get('model_variant', '--')}",
            "policy_period": f"{parsed_data.get('policy_details', {}).get('period_of_policy', {}).get('own_damage_cover_and_optional_covers', {}).get('from', '--')} to {parsed_data.get('policy_details', {}).get('period_of_policy', {}).get('own_damage_cover_and_optional_covers', {}).get('to', '--')}",
            "idv": parsed_data.get("vehicle_idv", [{}])[0].get("total_idv", "--"),
            "premium_amount": parsed_data.get("premium_details", {}).get("final_premium", "--"),
            "ncb_percentage": parsed_data.get("policy_details", {}).get("ncb_percent_current_policy", "--")
        }
        
        print("\n" + "="*70)
        print("✅ EXTRACTION COMPLETE")
        print(f"Company: {summary['insurance_company']}")
        print(f"Policy: {summary['policy_number']}")
        print(f"Vehicle: {summary['vehicle_number']}")
        print(f"Premium: {summary['premium_amount']}")
        print("="*70 + "\n")
        
        # Return response
        return {
            "status": "success",
            "summary": summary,
            "extraction_info": {
                "pages_processed": len(images),
                "characters_extracted": len(all_text),
                "average_per_page": len(all_text) // len(images) if images else 0,
                "page_stats": page_stats
            },
            "files": {
                "json_result": json_path,
                "debug_text": debug_file
            },
            "full_data": parsed_data
        }
        
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"\n❌ ERROR: {e}")
        print(error_trace)
        
        raise HTTPException(
            status_code=500,
            detail={
                "error": str(e),
                "type": type(e).__name__,
                "traceback": error_trace
            }
        )
    
    finally:
        # Cleanup uploaded file
        try:
            os.remove(pdf_path)
            print(f"🧹 Cleaned up: {pdf_path}")
        except:
            pass


if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "="*70)
    print("🚀 Insurance Document OCR API")
    print("="*70)
    print("✅ PDF to Image conversion enabled")
    print("✅ Multi-insurer support")
    print("✅ Structured JSON output")
    print("\n📍 Server: http://localhost:8000")
    print("📄 Docs: http://localhost:8000/docs")
    print("📤 Upload: POST http://localhost:8000/upload")
    print("="*70 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")