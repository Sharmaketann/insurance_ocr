#!/usr/bin/env python3
"""
OCR Module for Insurance Policy Processing

This module handles OCR extraction from PDF documents using PaddleOCR.
Converts PDF pages to images and applies OCR to extract text.
"""

import logging
from pathlib import Path
from typing import Optional, List
import tempfile
import os

# Set poppler path before importing pdf2image
current_dir = os.path.dirname(os.path.abspath(__file__))
poppler_path = os.path.join(current_dir, 'poppler_bin')
if os.path.exists(poppler_path):
    # Add poppler_bin to PATH so pdf2image can find the executables
    if poppler_path not in os.environ.get('PATH', '').split(os.pathsep):
        os.environ['PATH'] = poppler_path + os.pathsep + os.environ.get('PATH', '')
    
    # Also set POPPLER_BIN_DIR for compatibility
    os.environ['POPPLER_BIN_DIR'] = poppler_path

# Initialize logger after setting environment
logger = logging.getLogger(__name__)
logger.info(f"Added poppler_bin to PATH: {poppler_path}")

from pdf2image import convert_from_path
from paddleocr import PaddleOCR
import cv2
import numpy as np


class OCRExtractor:
    """OCR extractor using PaddleOCR with PDF to image conversion."""

    def __init__(self, lang: str = 'en', model_path: Optional[str] = None,
                 use_gpu: bool = False):
        """
        Initialize the OCR extractor.

        Args:
            lang: Language for OCR (default: 'en')
            model_path: Path to custom fine-tuned model (optional)
            use_gpu: Whether to use GPU for inference (default: False)
        """
        self.lang = lang
        self.use_gpu = use_gpu

        # Initialize PaddleOCR
        self.ocr = PaddleOCR(
            use_angle_cls=True,
            lang=lang,
            use_gpu=use_gpu,
            # ADD THESE:
            use_doc_orientation_classify=False,  # Disable doc rotation detection
            use_doc_unwarping=False,             # Disable unwarping (often causes issues on flat scans)
            use_textline_orientation=False,       # Disable textline orientation
            # Lower detection thresholds for faint/small text
            det_db_thresh=0.3,
            det_db_box_thresh=0.3,
            det_db_unclip_ratio=1.8,
            drop_score=0.3,
        )

    def convert_pdf_to_images(self, pdf_path: str, dpi: int = 300) -> List[np.ndarray]:
        """
        Convert PDF pages to images.

        Args:
            pdf_path: Path to PDF file
            dpi: DPI for image conversion (higher = better quality, slower)

        Returns:
            List of numpy arrays representing images
        """
        try:
            # Convert PDF to PIL images
            pil_images = convert_from_path(pdf_path, dpi=dpi)

            # Convert PIL to numpy arrays
            images = []
            for pil_img in pil_images:
                # Convert to RGB numpy array
                img_array = np.array(pil_img)
                # Convert RGB to BGR for OpenCV compatibility
                img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                images.append(img_array)

            logger.info(f"Converted PDF to {len(images)} images")
            return images

        except Exception as e:
            logger.error(f"Error converting PDF to images: {str(e)}")
            raise

    def extract_text_from_image(self, image: np.ndarray) -> str:
        """
        Extract text from a single image using PaddleOCR.

        Args:
            image: Image as numpy array

        Returns:
            Extracted text string
        """
        try:
            # === PREPROCESSING START ===
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

            # Enhance contrast using CLAHE (great for faint text)
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(gray)

            # Binarization with Otsu's threshold (excellent for documents)
            _, binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

            # Slight dilation to connect broken characters
            kernel = np.ones((2, 2), np.uint8)
            binary = cv2.dilate(binary, kernel, iterations=1)

            # Convert back to BGR format expected by PaddleOCR
            preprocessed = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
            # === PREPROCESSING END ===

            # Optional: Save preprocessed image for debugging (remove later)
            # cv2.imwrite(f"debug_preprocessed_page.jpg", preprocessed)

            # Run OCR on the preprocessed image
            results = self.ocr.ocr(preprocessed, cls=True)

            # Extract text
            extracted_text = ""
            if results and results[0]:
                for line in results[0]:
                    if line and len(line) > 1:
                        text = line[1][0]
                        confidence = line[1][1]
                        # Lower threshold to catch more text (you can raise back to 0.5 later)
                        if confidence > 0.3:
                            extracted_text += text + " "

            return extracted_text.strip()

        except Exception as e:
            logger.error(f"Error extracting text from image: {str(e)}")
            return ""

    def extract_text_from_images(self, images: List[np.ndarray]) -> str:
        """
        Extract text from multiple images and combine.

        Args:
            images: List of images as numpy arrays

        Returns:
            Combined extracted text from all images
        """
        combined_text = ""
        total_pages = len(images)

        for i, image in enumerate(images):
            logger.info(f"Processing page {i + 1}/{total_pages}")
            page_text = self.extract_text_from_image(image)
            combined_text += page_text + "\n\n"

        return combined_text.strip()


def extract_text_from_pdf(pdf_path: str, lang: str = 'en',
                         model_path: Optional[str] = None,
                         dpi: int = 400, use_gpu: bool = False) -> str:
    """
    Extract text from PDF using OCR.

    Args:
        pdf_path: Path to PDF file
        lang: Language for OCR
        model_path: Path to fine-tuned model (optional)
        dpi: DPI for PDF to image conversion
        use_gpu: Whether to use GPU

    Returns:
        Extracted text from the PDF
    """
    # Validate PDF exists
    if not Path(pdf_path).exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    # Initialize OCR extractor
    extractor = OCRExtractor(lang=lang, model_path=model_path, use_gpu=use_gpu)

    # Convert PDF to images
    images = extractor.convert_pdf_to_images(pdf_path, dpi=dpi)

    if not images:
        raise ValueError("No images extracted from PDF")

    # Extract text from all pages
    extracted_text = extractor.extract_text_from_images(images)

    logger.info(f"Successfully extracted {len(extracted_text)} characters from PDF")
    return extracted_text
