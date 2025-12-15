# Insurance Policy OCR Extractor

A production-ready Python application that extracts key details from insurance policy PDF documents using PaddleOCR and converts them into structured JSON format.

## Features

- **OCR Processing**: Uses PaddleOCR for accurate text extraction from PDF documents
- **PDF Support**: Converts PDF pages to images for OCR processing
- **Structured Parsing**: Rule-based parsing to extract insurance-specific fields
- **JSON Output**: Outputs data in a specific JSON format matching insurance policy structures
- **Fine-tuning Support**: Includes tools to fine-tune PaddleOCR models on custom datasets
- **CLI Interface**: Command-line interface with comprehensive options
- **Production Ready**: Error handling, logging, testing, and containerization support
- **Local Processing**: No cloud services required - runs entirely on local hardware
- **GPU/CPU Support**: Works with both GPU (CUDA) and CPU-only systems

## Installation

### Using Conda (Recommended)

```bash
# Clone or download the project
cd insurance-ocr

# Create conda environment
conda env create -f environment.yml
conda activate insurance-ocr-env

# Verify installation
python main.py --help
```

### Using pip

```bash
# Install dependencies
pip install -r requirements.txt
```

### Using Docker

```bash
# Build Docker image
docker build -t insurance-ocr .

# Run container
docker run -v $(pwd)/data:/app/data insurance-ocr python main.py --pdf_path /app/data/sample.pdf --output_json /app/data/output.json
```

## Quick Start

```bash
# Basic usage
python main.py --pdf_path input_policy.pdf --output_json output.json

# With fine-tuned model
python main.py --pdf_path input_policy.pdf --output_json output.json --use_finetuned_model /path/to/model

# With debug logging
python main.py --pdf_path input_policy.pdf --output_json output.json --log_level DEBUG
```

## JSON Output Format

The application extracts data into the following JSON structure:

```json
{
  "insurance_company": "Go Digit General Insurance Ltd.",
  "insurance_type": "Digit Two-Wheeler Insurance",
  "UIN_No": "IRDA/N158RP/MT0045V01202425",
  "insured_person": {
    "name": "KEDAR PRASAD SWARNKAR",
    "address": "P.NO.1 SHRI NATH NAGAR SHYOPUR, SANGANER, JAIPUR...",
    "mobile": "xxxxxxxx7913",
    "email": "mxxxxxxxxxxxxxxxx9@gxxxxxxcom",
    "aadhar_no": ""
  },
  "vehicle_details": {
    "vehicle_registration_no": "RJ14HP6790",
    "RTO_location": "Jaipur, RAJASTHAN",
    "make": "ROYAL ENFIELD",
    "model_variant": "CLASSIC/350 REDDITCH",
    "engine_no": "U3S5C1GM384448",
    "chassis_no": "ME3U3S5C1GM738872",
    "body_type": "Motor Cycle",
    "fuel_type": "Petrol",
    "mfg_year": "2016/0001-01-01",
    "seating_capacity": "2",
    "cubic_capacity": "350 CC"
  },
  "partner_details": {
    "partner_name": "Efficient Insurance Brokers Private Limited",
    "partner_code": "1000258",
    "partner_email": "generalinsurance@insureefficient.com",
    "partner_mobile_no": "--"
  },
  "policy_details": {
    "policy_no": "D226886697 / 04122025",
    "policy_issue_date": "04-Dec-2025",
    "invoice_no": "IA204268263",
    "invoice_date": "04-Dec-2025",
    "period_of_policy": {
      "own_damage_cover_and_optional_covers": {
        "from": "14-Dec-2025 00:00:01",
        "to": "13-Dec-2026 23:59:59"
      },
      "third_party_liability_cover": {
        "from": "14-Dec-2025 00:00:01",
        "to": "13-Dec-2026 23:59:59"
      }
    },
    "compulsory_deductible": "100",
    "voluntary_deductible": "0.00",
    "ncb_percent_current_policy": "50%",
    "additional_excess": "--",
    "coverages_opted": "Digit Two-Wheeler Insurance"
  },
  "vehicle_idv": [
    {
      "year": "Year 1",
      "vehicle_idv": "52000",
      "non_electrical_accessories_idv": "--",
      "electrical_accessories_idv": "--",
      "cng_lpg_idv": "--",
      "total_idv": "52000",
      "pa_owner_driver": "--"
    }
  ],
  "premium_details": {
    "own_damage_premium_a": {
      "own_damage_premium": "288.29",
      "ncb_50_percent": "288.29"
    },
    "liability_premium_b": {
      "basic_third_party_liability": "576.58",
      "total_act_premium": "1366.00"
    },
    "total_od_premium": "288.29",
    "net_premium": "1654.29",
    "cgst": "148.89",
    "sgst_utgst": "148.89",
    "total_gst": "297.78",
    "final_premium": "1952.07"
  },
  "nominee_details": [],
  "endorsement": {
    "invoice_number": "",
    "invoice_date": "",
    "net_premium": "0.00",
    "igst": "0.00",
    "cgst": "0.00",
    "sgst": "0.00",
    "utgst": "0.00",
    "cess": "0.00",
    "gross_premium": "0.00"
  },
  "other_details": {
    "previous_insurer": "Go Digit General Insurance Limited",
    "previous_policy_no": "D177192429",
    "im_t_endorsements": "IMT-22",
    "previous_policy_expiry_date": "13-Dec-2025",
    "gstin_uin_no": "Unregistered",
    "state_code": "8",
    "receipt_no": "RA257586988",
    "receipt_date": "04-Dec-2025",
    "nominee_details": "--"
  },
  "legal_and_general_rules": [
    "Geographical Area: Any accidental loss, damage and/or liability...",
    "Limitation as to Use: Only for use in accordance with the Motor Tariff...",
    "Big Legal words: NCB Declaration, Policy Declaration...",
    "Note: The policy is issued in utmost good faith..."
  ],
  "signature_info": {
    "signed_by": "Praveen Bhat",
    "designation": "Senior Vice President – Customer Experience",
    "policy_issue_date": "04-Dec-2025"
  }
}
```

## Fine-tuning Models

To improve accuracy on specific insurance document formats, you can fine-tune the PaddleOCR models:

### Prepare Dataset

1. Collect labeled images of insurance documents
2. Name files with their text content (e.g., `policy_number_D123456.jpg`)
3. Organize images in a directory

### Fine-tune Model

```bash
# Fine-tune on custom dataset
python finetune.py --dataset_path /path/to/labeled/images --output_model_path ./models/finetuned

# Use specific number of epochs
python finetune.py --dataset_path ./data --output_model_path ./models/finetuned --epochs 50

# Only prepare dataset (for inspection)
python finetune.py --dataset_path ./data --output_model_path ./models/finetuned --prepare_only
```

### Use Fine-tuned Model

```bash
python main.py --pdf_path input.pdf --output_json output.json --use_finetuned_model ./models/finetuned_inference
```

## Command Line Options

### Main Application

```
usage: main.py [-h] --pdf_path PDF_PATH --output_json OUTPUT_JSON
               [--use_finetuned_model MODEL_PATH] [--log_level {DEBUG,INFO,WARNING,ERROR}]
               [--lang LANG]

Extract insurance policy details from PDF using OCR

positional arguments:
  --pdf_path PDF_PATH     Path to the input PDF file
  --output_json OUTPUT_JSON
                        Path to save the extracted JSON data

optional arguments:
  --use_finetuned_model MODEL_PATH
                        Path to fine-tuned PaddleOCR model (optional)
  --log_level {DEBUG,INFO,WARNING,ERROR}
                        Set logging level (default: INFO)
  --lang LANG           Language for OCR (default: en)
```

### Fine-tuning Tool

```
usage: finetune.py [-h] --dataset_path DATASET_PATH --output_model_path OUTPUT_MODEL_PATH
                   [--config_path CONFIG_PATH] [--epochs EPOCHS]
                   [--base_model_path BASE_MODEL_PATH] [--prepare_only] [--export_only]

Fine-tune PaddleOCR models for insurance document processing

positional arguments:
  --dataset_path DATASET_PATH
                        Path to labeled dataset (images with text labels in filenames)
  --output_model_path OUTPUT_MODEL_PATH
                        Path to save the fine-tuned model

optional arguments:
  --config_path CONFIG_PATH
                        Path to custom config file (optional)
  --epochs EPOCHS       Number of training epochs (default: 100)
  --base_model_path BASE_MODEL_PATH
                        Path to base model for fine-tuning (optional)
  --prepare_only        Only prepare dataset, do not train
  --export_only         Only export trained model, do not train
```

## Architecture

```
insurance-ocr/
├── main.py                 # CLI entry point
├── ocr_module.py          # OCR extraction logic
├── parser.py              # Text parsing and JSON structuring
├── finetune.py            # Model fine-tuning utilities
├── tests/
│   └── test_extraction.py # Unit tests
├── requirements.txt       # Python dependencies
├── environment.yml        # Conda environment
├── Dockerfile            # Container configuration
└── README.md             # This file
```

## Dependencies

- **paddlepaddle/paddleocr**: OCR engine
- **pdf2image**: PDF to image conversion
- **Pillow**: Image processing
- **opencv-python**: Computer vision utilities
- **pytest**: Testing framework
- **numpy/pandas**: Data processing

## System Requirements

- **Python**: 3.9+
- **OS**: Windows, macOS, or Linux
- **Memory**: 4GB+ RAM recommended
- **Storage**: 2GB+ for models and dependencies
- **GPU**: Optional, NVIDIA GPU with CUDA for faster processing

## Performance Optimization

- **Batch Processing**: Processes multiple PDF pages efficiently
- **Confidence Filtering**: Filters out low-confidence OCR results
- **Memory Management**: Processes images sequentially to manage memory usage
- **GPU Acceleration**: Automatic GPU detection and utilization when available

## Troubleshooting

### Common Issues

1. **PDF Processing Errors**

   - Ensure PDF is not password-protected
   - Check PDF is not corrupted
   - Try different DPI settings (default: 300)

2. **Low OCR Accuracy**

   - Fine-tune model on similar documents
   - Ensure good image quality
   - Check document language settings

3. **Memory Issues**

   - Process one PDF at a time
   - Reduce DPI for large documents
   - Use CPU mode if GPU memory is insufficient

4. **Installation Problems**
   - Use conda environment for dependency management
   - Install system dependencies (poppler-utils, etc.)
   - Check Python version compatibility

### Debug Mode

Run with debug logging to see detailed processing information:

```bash
python main.py --pdf_path input.pdf --output_json output.json --log_level DEBUG
```

## Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest

# Run tests
pytest tests/

# Run specific test
pytest tests/test_extraction.py::TestInsuranceParser::test_parse_complete_document
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:

1. Check the troubleshooting section
2. Review existing GitHub issues
3. Create a new issue with detailed information

## Version History

- **v1.0.0**: Initial release with basic OCR extraction and parsing
- Support for fine-tuning, Docker, and comprehensive testing
