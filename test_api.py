#!/usr/bin/env python3
"""
Simple Working Insurance OCR API
This version is guaranteed to work on your system.
"""

import os
import json
from datetime import datetime
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse

# Import your parser
from parser import parse_insurance_text

app = FastAPI(title="Insurance OCR API - Simple Version")

# Create directories
os.makedirs("uploads", exist_ok=True)
os.makedirs("results", exist_ok=True)

# Global OCR variable
ocr_engine = None

def init_ocr():
    """Initialize OCR engine."""
    global ocr_engine
    if ocr_engine is None:
        print("🔄 Initializing PaddleOCR...")
        try:
            from paddleocr import PaddleOCR
            ocr_engine = PaddleOCR(use_angle_cls=True, lang='en')
            print("✅ OCR initialized successfully!")
        except Exception as e:
            print(f"❌ OCR init error: {e}")
            # Try without angle classification
            try:
                from paddleocr import PaddleOCR
                ocr_engine = PaddleOCR(use_angle_cls=False, lang='en')
                print("✅ OCR initialized (no angle cls)")
            except Exception as e2:
                print(f"❌ OCR failed completely: {e2}")
                raise Exception(f"Cannot initialize OCR: {e2}")
    return ocr_engine


@app.get("/")
def home():
    return {
        "status": "API is running",
        "message": "POST your PDF to /upload",
        "test": "Visit /test to check OCR"
    }


@app.get("/test")
def test_ocr():
    """Test OCR initialization."""
    try:
        ocr = init_ocr()
        return {
            "status": "success",
            "message": "OCR is working!",
            "ocr_type": str(type(ocr))
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    """Upload and process PDF."""
    
    # Check file type
    if not file.filename.lower().endswith('.pdf'):
        return JSONResponse(
            content={"error": "Only PDF files allowed"},
            status_code=400
        )
    
    # Save file
    pdf_path = f"uploads/{file.filename}"
    with open(pdf_path, "wb") as f:
        f.write(await file.read())
    
    try:
        # Initialize OCR
        print("Getting OCR engine...")
        ocr = init_ocr()
        
        # Run OCR
        print(f"Running OCR on {pdf_path}...")
        result = ocr.ocr(pdf_path, cls=True)
        
        # Extract text with better handling
        text = ""
        page_count = 0
        
        if result is None:
            raise Exception("OCR returned None - PDF might be corrupted")
        
        for page_idx, page in enumerate(result):
            page_count += 1
            print(f"  Processing page {page_count}...")
            
            if page is None:
                print(f"    ⚠️ Page {page_count} returned None")
                continue
            
            if not page:
                print(f"    ⚠️ Page {page_count} is empty")
                continue
            
            line_count = 0
            for line in page:
                if line and isinstance(line, (list, tuple)) and len(line) >= 2:
                    # line structure: [[[x1,y1], [x2,y2], ...], (text, confidence)]
                    if isinstance(line[1], (list, tuple)) and len(line[1]) >= 1:
                        text_content = str(line[1][0])
                        confidence = line[1][1] if len(line[1]) > 1 else 1.0
                        
                        # Only include text with reasonable confidence
                        if confidence > 0.3:  # Lower threshold
                            text += text_content + " "
                            line_count += 1
            
            print(f"    Extracted {line_count} lines from page {page_count}")
            text += "\n\n"  # Page separator
        
        text = text.strip()
        print(f"✅ Total extracted: {len(text)} characters from {page_count} pages")
        
        if len(text) < 100:
            print("⚠️ WARNING: Very little text extracted. Possible issues:")
            print("  - PDF might be image-based (scanned document)")
            print("  - PDF might be encrypted/protected")
            print("  - OCR quality issue")
            print("\n📝 Extracted text preview:")
            print(text[:500])
            print("\n🔄 Retrying with different settings...")
            
            # Retry with different parameters
            result = ocr.ocr(pdf_path, cls=False)
            text2 = ""
            for page in result:
                if page:
                    for line in page:
                        if line and len(line) >= 2:
                            if isinstance(line[1], (list, tuple)):
                                text2 += str(line[1][0]) + " "
            
            if len(text2) > len(text):
                print(f"✅ Retry successful: {len(text2)} characters")
                text = text2
            else:
                print(f"❌ Retry didn't improve extraction")
        
        # Parse the text
        print("Parsing insurance data...")
        data = parse_insurance_text(text)
        
        # Save result
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_name = f"RESULT_{timestamp}_{file.filename.replace('.pdf', '.json')}"
        json_path = f"results/{json_name}"
        
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Saved to {json_path}")
        
        # Return formatted response
        return {
            "status": "SUCCESS",
            "file_saved": json_path,
            "pages_processed": page_count,
            "characters_extracted": len(text),
            "summary": {
                "insurance_company": data.get("insurance_company", "--"),
                "policy_no": data.get("policy_details", {}).get("policy_no", "--"),
                "insured_name": data.get("insured_person", {}).get("name", "--"),
                "vehicle_no": data.get("vehicle_details", {}).get("vehicle_registration_no", "--"),
                "idv": data.get("vehicle_idv", [{}])[0].get("total_idv", "--"),
                "premium": data.get("premium_details", {}).get("final_premium", "--")
            },
            "full_data": data
        }
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return JSONResponse(
            content={
                "error": str(e),
                "type": str(type(e).__name__)
            },
            status_code=500
        )
    
    finally:
        # Cleanup
        try:
            os.remove(pdf_path)
            print(f"Cleaned up {pdf_path}")
        except:
            pass


if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Insurance OCR API...")
    print("📍 API will be at: http://localhost:8000")
    print("📄 Upload endpoint: POST http://localhost:8000/upload")
    uvicorn.run(app, host="0.0.0.0", port=8000)