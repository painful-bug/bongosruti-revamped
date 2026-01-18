"""
Application configuration for BongoSruti.
"""

import os
from pathlib import Path

# Base paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
STATIC_DIR = BACKEND_DIR / "static"
AUDIO_DIR = STATIC_DIR / "audio"
TEMP_DIR = BACKEND_DIR / "temp"

# Ensure directories exist
STATIC_DIR.mkdir(exist_ok=True)
AUDIO_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

# API settings
API_PREFIX = "/api"
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# OCR settings
TESSERACT_LANG = "ben"  # Bengali language code for Tesseract
OCR_DPI = 300  # Target DPI for OCR preprocessing
POPPLER_PATH = r"C:\Program Files\poppler-25.12.0\Library\bin"


# TTS settings
TTS_LANG = "bn"  # Bengali language code for gTTS
TTS_SLOW = False  # Normal speech speed

# File upload settings
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB
ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/tiff", "image/bmp"}
ALLOWED_PDF_TYPE = "application/pdf"

# Audio settings
AUDIO_FORMAT = "mp3"

# Bengali text settings
BENGALI_SENTENCE_DELIMITERS = r"[।!?]+"  # Bengali danda and punctuation
