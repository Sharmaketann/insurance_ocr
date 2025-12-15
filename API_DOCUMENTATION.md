# Insurance OCR API Documentation

## Overview

This API provides OCR (Optical Character Recognition) functionality to extract structured data from Indian insurance policy PDFs. It supports multiple insurance companies and returns parsed data in JSON format.

## Base URL

```
http://localhost:8000
```

## Authentication

No authentication required for current version.

## Endpoints

### 1. Home

**GET /**

Returns basic API information and available endpoints.

**Response:**

```json
{
  "service": "Insurance Document OCR API",
  "version": "1.0.0",
  "status": "running",
  "supported_insurers": [
    "Go Digit",
    "Royal Sundaram",
    "HDFC ERGO",
    "TATA AIG",
    "SBI General",
    "Kotak Mahindra",
    "ICICI Lombard",
    "Bajaj Allianz",
    "National Insurance",
    "United India",
    "IFFCO-TOKIO",
    "Shriram General",
    "Universal Sompo"
  ],
  "endpoints": {
    "upload": "POST /upload - Upload insurance PDF",
    "health": "GET /health - Check API status"
  }
}
```

**cURL Example:**

```bash
curl -X GET "http://localhost:8000/"
```

### 2. Health Check

**GET /health**

Checks the API and OCR engine status.

**Response:**

```json
{
  "status": "healthy",
  "ocr_engine": "ready",
  "timestamp": "2025-12-15T14:40:45.123456"
}
```

**cURL Example:**

```bash
curl -X GET "http://localhost:8000/health"
```

### 3. Upload Insurance PDF

**POST /upload**

Upload an insurance policy PDF for OCR processing and data extraction.

**Parameters:**

- `file` (form-data): PDF file to process

**Supported File Types:**

- PDF files only (.pdf extension)

**Response:**

```json
{
  "status": "success",
  "summary": {
    "insurance_company": "HDFC ERGO General Insurance Company Ltd.",
    "policy_number": "POL/2024/12345",
    "insured_name": "John Doe",
    "vehicle_number": "MH12AB1234",
    "vehicle_make_model": "MARUTI SUZUKI SWIFT VXI",
    "policy_period": "01/01/2024 to 31/12/2024",
    "idv": "500000",
    "premium_amount": "12500",
    "ncb_percentage": "20"
  },
  "extraction_info": {
    "pages_processed": 4,
    "characters_extracted": 15420,
    "average_per_page": 3855,
    "page_stats": [
      { "page": 1, "characters": 4200 },
      { "page": 2, "characters": 3800 },
      { "page": 3, "characters": 3950 },
      { "page": 4, "characters": 3470 }
    ]
  },
  "files": {
    "json_result": "results/RESULT_20251215_144045_policy.json",
    "debug_text": "debug/extracted_20251215_144045.txt"
  },
  "full_data": {
    // Complete parsed JSON data
  }
}
```

**cURL Examples:**

Upload a PDF file:

```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@/path/to/insurance_policy.pdf"
```

Using with a specific file:

```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@policy.pdf" \
  -H "Content-Type: multipart/form-data"
```

**Error Responses:**

Invalid file type:

```json
{
  "detail": "Only PDF files are supported"
}
```

Processing error:

```json
{
  "detail": {
    "error": "OCR processing failed",
    "type": "OCRError",
    "traceback": "..."
  }
}
```

### 4. Test OCR (Test API only)

**GET /test**

Test if OCR engine is properly initialized.

**Response:**

```json
{
  "status": "success",
  "message": "OCR is working!",
  "ocr_type": "<class 'paddleocr.paddleocr.PaddleOCR'>"
}
```

**cURL Example:**

```bash
curl -X GET "http://localhost:8000/test"
```

## Supported Insurance Companies

The API supports OCR extraction from policies of the following Indian insurance companies:

- Go Digit General Insurance
- Royal Sundaram General Insurance
- HDFC ERGO General Insurance
- TATA AIG General Insurance
- SBI General Insurance
- Kotak Mahindra General Insurance
- ICICI Lombard General Insurance
- Bajaj Allianz General Insurance
- National Insurance Company
- United India Insurance
- IFFCO-TOKIO General Insurance
- Shriram General Insurance
- Universal Sompo General Insurance

## Data Extraction Fields

The API extracts the following key information from insurance policies:

### Policy Information

- Insurance Company Name
- Policy Number
- Policy Period (From/To dates)
- Issue Date
- NCB (No Claim Bonus) Percentage

### Insured Person Details

- Full Name
- Address
- Contact Information
- Email ID

### Vehicle Details

- Registration Number
- Make and Model
- Manufacturing Year
- Engine Number
- Chassis Number
- Vehicle Type (Private Car, Two Wheeler, etc.)

### Coverage Information

- Insured Declared Value (IDV)
- Own Damage Coverage
- Third Party Liability
- Additional Covers (Zero Depreciation, Engine Protection, etc.)

### Premium Details

- Basic Premium
- GST Amount
- Final Premium Amount
- Payment Status

### Claim History

- Previous Claims (if any)
- Claim Amounts
- Claim Dates

## File Outputs

For each successful upload, the API creates:

1. **JSON Result File** (`results/RESULT_[timestamp]_[filename].json`)

   - Complete structured data extraction
   - Located in the `results/` directory

2. **Debug Text File** (`debug/extracted_[timestamp].txt`)
   - Raw OCR extracted text
   - Located in the `debug/` directory

## Installation and Setup

### Prerequisites

- Python 3.8+
- Poppler (for PDF processing) - Install from: https://blog.alivate.com.au/poppler-windows/
- Tesseract OCR (for fallback OCR) - Install from: https://github.com/UB-Mannheim/tesseract/wiki

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd insurance-ocr-api

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On Linux/Mac

# Install Python dependencies
pip install -r requirements.txt

# Or install as package
pip install -e .

# Install system dependencies (Poppler and Tesseract)
# Download and install Poppler: https://blog.alivate.com.au/poppler-windows/
# Download and install Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
```

### Running the API

```bash
# Run with uvicorn
uvicorn api:app --host 0.0.0.0 --port 8000

# Or run directly
python api.py
```

### Docker Setup

```bash
# Build Docker image
docker build -t insurance-ocr-api .

# Run container
docker run -p 8000:8000 insurance-ocr-api
```

## API Versions

There are multiple API implementations available:

1. **`api.py`** - Production version with PaddleOCR
2. **`final_api.py`** - Tesseract-based version for image PDFs
3. **`test_api.py`** - Simplified test version

## Error Handling

The API provides detailed error messages and appropriate HTTP status codes:

- `400 Bad Request` - Invalid file type or request format
- `500 Internal Server Error` - Processing or OCR errors

## Rate Limiting

No rate limiting implemented in current version.

## Support

For support or issues, please check:

- API logs for detailed error information
- Debug files in the `debug/` directory
- OCR quality issues may require PDF preprocessing

## Changelog

### Version 1.0.0

- Initial release
- Support for major Indian insurance companies
- Multi-engine OCR support (PaddleOCR + Tesseract)
- Structured JSON output
- Comprehensive error handling
