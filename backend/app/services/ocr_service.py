"""
Bengali OCR service with EasyOCR (default) and Tesseract support.

Provides text extraction optimized for Bengali script,
including compound characters (যুক্তাক্ষর).
"""

import easyocr
import pytesseract
from pathlib import Path
from PIL import Image, ImageEnhance, ImageOps
import numpy as np
import shutil
from app.logging_config import get_logger
from app.config import TESSERACT_LANG

logger = get_logger(__name__)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# OCR Engine options
OCR_ENGINE_EASYOCR = "easyocr"
OCR_ENGINE_TESSERACT = "tesseract"
DEFAULT_OCR_ENGINE = OCR_ENGINE_TESSERACT

# EasyOCR reader (lazy loaded)
_easyocr_reader = None


def get_easyocr_reader():
    """
    Get or create EasyOCR reader instance.
    Lazy loaded to avoid startup delay.
    """
    global _easyocr_reader
    if _easyocr_reader is None:
        logger.info("Initializing EasyOCR reader for Bengali...")
        _easyocr_reader = easyocr.Reader(['bn', 'en'], gpu=False)
        logger.info("EasyOCR reader initialized")
    return _easyocr_reader


def enhance_image_for_ocr(image: Image.Image) -> Image.Image:
    """
    Enhance image contrast for better text-background separation.
    
    Args:
        image: PIL Image object
        
    Returns:
        Enhanced PIL Image
    """
    # Convert to RGB if necessary
    if image.mode not in ('RGB', 'L'):
        image = image.convert('RGB')
    
    # Convert to grayscale for better contrast enhancement
    if image.mode == 'RGB':
        gray_image = ImageOps.grayscale(image)
    else:
        gray_image = image
    
    # Increase contrast significantly
    contrast_enhancer = ImageEnhance.Contrast(gray_image)
    enhanced = contrast_enhancer.enhance(2.0)
    
    # Increase sharpness
    sharpness_enhancer = ImageEnhance.Sharpness(enhanced)
    enhanced = sharpness_enhancer.enhance(1.5)
    
    logger.debug("Image enhanced: contrast=2.0, sharpness=1.5")
    
    return enhanced


def extract_with_easyocr(image: Image.Image) -> str:
    """
    Extract text using EasyOCR.
    
    Args:
        image: PIL Image object
        
    Returns:
        Extracted text
    """
    reader = get_easyocr_reader()
    
    # Convert PIL to numpy array
    image_np = np.array(image)
    
    # Run EasyOCR
    results = reader.readtext(image_np, detail=0, paragraph=True)
    
    # Join all detected text
    text = '\n'.join(results)
    
    return text.strip()


def extract_with_tesseract(image: Image.Image) -> str:
    """
    Extract text using Tesseract.
    
    Args:
        image: PIL Image object
        
    Returns:
        Extracted text
    """
    # Tesseract configuration for Bengali
    custom_config = (
        f'--oem 1 '
        f'--psm 3 '
        f'-l {TESSERACT_LANG} '
        f'-c preserve_interword_spaces=1'
    )
    
    text = pytesseract.image_to_string(image, config=custom_config)
    
    return text.strip()


def extract_text_from_image(image_path: str, engine: str = DEFAULT_OCR_ENGINE) -> str:
    """
    Extract Bengali text from an image file.
    
    Args:
        image_path: Path to the image file
        engine: OCR engine to use ('easyocr' or 'tesseract')
        
    Returns:
        Extracted Bengali text
        
    Raises:
        FileNotFoundError: If image file doesn't exist
        ValueError: If OCR fails
    """
    path = Path(image_path)
    if not path.exists():
        logger.error("Image file not found: %s", image_path)
        raise FileNotFoundError(f"Image file not found: {image_path}")
    
    logger.info("Starting OCR on image: %s (engine: %s)", path.name, engine)
    
    try:
        # Open image with PIL
        pil_image = Image.open(str(path))
        
        # Enhance image for better OCR
        enhanced_image = enhance_image_for_ocr(pil_image)
        
        # Extract text based on engine
        if engine == OCR_ENGINE_EASYOCR:
            text = extract_with_easyocr(enhanced_image)
        else:
            text = extract_with_tesseract(enhanced_image)
        
        logger.info("OCR extracted %d characters (engine: %s)", len(text), engine)
        
        return text
        
    except Exception as e:
        logger.error("OCR failed: %s", str(e), exc_info=True)
        raise ValueError(f"OCR processing failed: {str(e)}")


def extract_text_from_pil_image(pil_image: Image.Image, engine: str = DEFAULT_OCR_ENGINE) -> str:
    """
    Extract Bengali text from a PIL Image object.
    
    Used for processing PDF pages converted to images.
    
    Args:
        pil_image: PIL Image object
        engine: OCR engine to use ('easyocr' or 'tesseract')
        
    Returns:
        Extracted Bengali text
    """
    logger.info("Starting OCR on PIL image (engine: %s)", engine)
    
    try:
        # Enhance image for better OCR
        enhanced_image = enhance_image_for_ocr(pil_image)
        
        # Extract text based on engine
        if engine == OCR_ENGINE_EASYOCR:
            text = extract_with_easyocr(enhanced_image)
        else:
            text = extract_with_tesseract(enhanced_image)
        
        logger.info("OCR extracted %d characters (engine: %s)", len(text), engine)
        
        return text
        
    except Exception as e:
        logger.error("OCR on PIL image failed: %s", str(e), exc_info=True)
        raise ValueError(f"OCR processing failed: {str(e)}")


def check_poppler_installed():
    """
    Check if poppler is installed and in PATH.
    Raises RuntimeError if not found.
    """
    if shutil.which("pdftoppm") is None:
        logger.error("Poppler is not installed or not in PATH. Please install poppler-utils and ensure 'pdftoppm' is available.")
        raise RuntimeError("Poppler is not installed or not in PATH. Please install poppler-utils and ensure 'pdftoppm' is available.")


def extract_text_from_pdf(pdf_path: str, engine: str = DEFAULT_OCR_ENGINE) -> str:
    """
    Extract Bengali text from a scanned PDF file.
    
    Args:
        pdf_path: Path to the PDF file
        engine: OCR engine to use ('easyocr' or 'tesseract')
        
    Returns:
        Extracted Bengali text
        
    Raises:
        FileNotFoundError: If PDF file doesn't exist
        RuntimeError: If poppler is not installed
        ValueError: If OCR fails
    """
    path = Path(pdf_path)
    if not path.exists():
        logger.error("PDF file not found: %s", pdf_path)
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    check_poppler_installed()

    try:
        from pdf2image import convert_from_path
        images = convert_from_path(str(path))
        text = ""
        for pil_image in images:
            text += extract_text_from_pil_image(pil_image, engine) + "\n"
        return text.strip()
    except Exception as e:
        logger.error("Scanned PDF OCR failed: %s", str(e), exc_info=True)
        raise ValueError(f"Scanned PDF OCR failed: {str(e)}")
