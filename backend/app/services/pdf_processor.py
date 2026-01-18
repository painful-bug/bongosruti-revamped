"""
PDF processing service.

Handles both text-based and scanned (image-based) PDFs.
"""

import fitz  # PyMuPDF
from pathlib import Path
from typing import Tuple, List
from pdf2image import convert_from_path
from PIL import Image
from app.logging_config import get_logger
from app.services.ocr_service import extract_text_from_pil_image
from app.config import POPPLER_PATH

logger = get_logger(__name__)

# Minimum text length to consider a PDF as text-based
MIN_TEXT_LENGTH = 50


def is_scanned_pdf(pdf_path: str) -> bool:
    """
    Detect if a PDF is scanned (image-based) or text-based.
    
    A PDF is considered scanned if it has minimal extractable text.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        True if PDF is scanned, False if text-based
    """
    try:
        doc = fitz.open(pdf_path)
        total_text = ""
        
        for page in doc:
            total_text += page.get_text()
            # Early exit if we find enough text
            if len(total_text) > MIN_TEXT_LENGTH:
                doc.close()
                logger.info("PDF detected as text-based")
                return False
        
        doc.close()
        logger.info("PDF detected as scanned (image-based)")
        return len(total_text.strip()) < MIN_TEXT_LENGTH
        
    except Exception as e:
        logger.error("Error detecting PDF type: %s", str(e))
        # Default to scanned if detection fails
        return True


def extract_text_from_text_pdf(pdf_path: str) -> str:
    """
    Extract text from a text-based PDF.
    
    Uses PyMuPDF to directly extract Unicode text.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        Extracted text
    """
    logger.info("Extracting text from text-based PDF: %s", pdf_path)
    
    try:
        doc = fitz.open(pdf_path)
        text_parts = []
        
        for page_num, page in enumerate(doc):
            page_text = page.get_text()
            if page_text.strip():
                text_parts.append(page_text)
                logger.debug("Page %d: extracted %d characters", page_num + 1, len(page_text))
        
        doc.close()
        
        full_text = "\n".join(text_parts)
        logger.info("Total extracted text: %d characters from %d pages", len(full_text), len(text_parts))
        
        return full_text.strip()
        
    except Exception as e:
        logger.error("Failed to extract text from PDF: %s", str(e), exc_info=True)
        raise ValueError(f"PDF text extraction failed: {str(e)}")


def extract_text_from_scanned_pdf(pdf_path: str, dpi: int = 300) -> str:
    """
    Extract text from a scanned PDF using OCR.
    
    Converts each page to an image and performs OCR.
    
    Args:
        pdf_path: Path to the PDF file
        dpi: Resolution for page conversion (higher = better OCR but slower)
        
    Returns:
        Extracted text from all pages
    """
    logger.info("Extracting text from scanned PDF: %s", pdf_path)
    
    try:
        # Convert PDF pages to images
        logger.debug("Converting PDF pages to images at %d DPI", dpi)
        images = convert_from_path(pdf_path, dpi=dpi, poppler_path=POPPLER_PATH)
        
        logger.info("PDF has %d pages", len(images))
        
        text_parts = []
        
        for page_num, image in enumerate(images):
            logger.debug("Processing page %d/%d", page_num + 1, len(images))
            
            # OCR the page image
            page_text = extract_text_from_pil_image(image)
            
            if page_text.strip():
                text_parts.append(page_text)
                logger.debug("Page %d: extracted %d characters via OCR", page_num + 1, len(page_text))
        
        full_text = "\n".join(text_parts)
        logger.info("Total OCR extracted text: %d characters from %d pages", len(full_text), len(text_parts))
        
        return full_text.strip()
        
    except Exception as e:
        logger.error("Failed to OCR scanned PDF: %s", str(e), exc_info=True)
        raise ValueError(f"Scanned PDF OCR failed: {str(e)}")


def process_pdf(pdf_path: str) -> Tuple[str, bool]:
    """
    Process a PDF file and extract Bengali text.
    
    Automatically detects if the PDF is scanned or text-based
    and uses the appropriate extraction method.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        Tuple of (extracted_text, is_scanned)
    """
    path = Path(pdf_path)
    if not path.exists():
        logger.error("PDF file not found: %s", pdf_path)
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    logger.info("Processing PDF: %s", path.name)
    
    # Detect PDF type
    scanned = is_scanned_pdf(pdf_path)
    
    if scanned:
        text = extract_text_from_scanned_pdf(pdf_path)
    else:
        text = extract_text_from_text_pdf(pdf_path)
    
    return text, scanned
