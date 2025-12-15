#!/usr/bin/env python3

from setuptools import setup, find_packages
import os

# Read the contents of README.md
this_directory = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

setup(
    name="insurance-ocr-api",
    version="1.0.0",
    author="Insurance OCR Team",
    author_email="support@insurance-ocr.com",
    description="OCR API for extracting structured data from Indian insurance policy PDFs",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-repo/insurance-ocr-api",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Image Recognition",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=[
        "paddlepaddle>=2.5.0",
        "paddleocr>=2.7.0",
        "pdf2image>=1.17.0",
        "Pillow>=9.0.0",
        "opencv-python>=4.5.0",
        "pytest>=7.0.0",
        "numpy>=1.21.0",
        "pandas>=1.3.0",
        "fastapi>=0.104.0",
        "uvicorn>=0.24.0",
        "python-multipart>=0.0.6",
    ],
    extras_require={
        "dev": [
            "black",
            "flake8",
            "mypy",
            "pytest-cov",
        ],
    },
    entry_points={
        "console_scripts": [
            "insurance-ocr-api=api:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
