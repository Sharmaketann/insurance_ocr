# diagnose.py or api.py  ←  FINAL WORKING VERSION FOR PADDLEOCR 3.x
import os
import json
from datetime import datetime
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from paddleocr import PaddleOCR
from parser import parse_insurance_text  # your parser

app = FastAPI(title="Insurance OCR API - WORKING")

# Correct init for PaddleOCR 3.x
ocr = PaddleOCR(lang='en', use_textline_orientation=True)  # enables angle cls

@app.get("/")
def home():
    return {"message": "API LIVE - POST /upload"}

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith('.pdf'):
        return {"error": "PDF only"}

    os.makedirs("uploads", exist_ok=True)
    os.makedirs("results", exist_ok=True)
    os.makedirs("debug", exist_ok=True)

    pdf_path = f"uploads/{file.filename}"
    with open(pdf_path, "wb") as f:
        f.write(await file.read())

    try:
        # CORRECT CALL FOR PADDLEOCR 3.x
        result = ocr.predict(pdf_path)   # <-- NO extra arguments!

        text = ""
        for page in result:
            for line in page:
                text += line[1][0] + "\n"

        # Save raw text for debug
        debug_path = f"debug/raw_text_{datetime.now():%Y%m%d_%H%M%S}.txt"
        with open(debug_path, "w", encoding="utf-8") as f:
            f.write(text)

        # Parse
        data = parse_insurance_text(text)

        # Save JSON
        json_path = f"results/RESULT_{datetime.now():%Y%m%d_%H%M%S}_{file.filename.replace('.pdf', '.json')}"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return {
            "status": "SUCCESS",
            "characters_extracted": len(text),
            "saved_json": json_path,
            "debug_text": debug_path,
            "preview": {
                "Name": data["insured_person"]["name"],
                "Vehicle": data["vehicle_details"]["vehicle_registration_no"],
                "Policy No": data["policy_details"]["policy_no"],
                "IDV Year 1": data["vehicle_idv"][0]["vehicle_idv"] if data["vehicle_idv"] else "--"
            },
            "full_data": data
        }

    except Exception as e:
        import traceback
        return {"error": str(e), "traceback": traceback.format_exc()}

    finally:
        try:
            os.remove(pdf_path)
        except:
            pass