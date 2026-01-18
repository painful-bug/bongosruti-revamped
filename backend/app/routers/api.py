"""
API router for BongoSruti endpoints.

Provides endpoints for:
- Image OCR and TTS
- PDF processing and TTS
- Health check
"""

import os
import uuid
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from fastapi.responses import JSONResponse
from app.logging_config import get_logger
from app.config import (
    TEMP_DIR, 
    ALLOWED_IMAGE_TYPES, 
    ALLOWED_PDF_TYPE,
    MAX_FILE_SIZE
)
from app.models.schemas import ProcessingResponse, ErrorResponse, HealthResponse
from app.services.ocr_service import extract_text_from_image
from app.services.pdf_processor import process_pdf
from app.services.tts_service import generate_audio, estimate_duration
from app.services.text_segmenter import segment_text
from app.services.announcement_service import generate_announcement, get_announcement_text, ANNOUNCEMENTS

logger = get_logger(__name__)

router = APIRouter(prefix="/api", tags=["api"])


def save_upload_file(upload_file: UploadFile, suffix: str) -> str:
    """
    Save uploaded file to temp directory.
    
    Args:
        upload_file: FastAPI UploadFile
        suffix: File extension (e.g., '.png', '.pdf')
        
    Returns:
        Path to saved file
    """
    file_id = str(uuid.uuid4())
    temp_path = TEMP_DIR / f"{file_id}{suffix}"
    
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    
    logger.debug("Saved uploaded file to: %s", temp_path)
    return str(temp_path)


def cleanup_temp_file(file_path: str) -> None:
    """Remove temporary file."""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.debug("Cleaned up temp file: %s", file_path)
    except Exception as e:
        logger.warning("Failed to cleanup temp file %s: %s", file_path, str(e))


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    
    Returns service status and version info.
    """
    logger.debug("Health check requested")
    return HealthResponse()


@router.get("/announce/{key}")
async def get_announcement(key: str, filename: str = None, speed: float = None, message: str = None):
    """
    Get a pre-defined announcement audio file.
    
    Args:
        key: Announcement key (e.g., 'playing', 'paused', 'help')
        filename: Optional filename for file_selected announcement
        speed: Optional speed for speed_change announcement
        message: Optional error message
    """
    # Build format kwargs
    kwargs = {}
    if filename:
        kwargs['filename'] = filename
    if speed:
        kwargs['speed'] = speed
    if message:
        kwargs['message'] = message
    
    # Get announcement text
    text = get_announcement_text(key, **kwargs)
    
    if not text:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown announcement key: {key}"
        )
    
    # Generate audio
    audio_url = generate_announcement(text)
    
    if not audio_url:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate announcement"
        )
    
    return {"audio_url": audio_url, "text": text}


@router.post("/announce")
async def create_announcement(text: str):
    """
    Generate a custom announcement audio file.
    
    Args:
        text: Text to announce in English
    """
    if not text or not text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Text is required"
        )
    
    audio_url = generate_announcement(text.strip())
    
    if not audio_url:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate announcement"
        )
    
    return {"audio_url": audio_url, "text": text}


@router.get("/announcements")
async def list_announcements():
    """
    List all available pre-defined announcements.
    """
    return {"announcements": ANNOUNCEMENTS}

@router.post(
    "/process-image",
    response_model=ProcessingResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def process_image(file: UploadFile = File(...)):
    """
    Process an image file: OCR -> TTS.
    
    Accepts image files (PNG, JPEG, TIFF, BMP) with Bengali text.
    Returns audio URL and text segmentation for navigation.
    """
    logger.info("Received image upload: %s, type: %s", file.filename, file.content_type)
    
    # Validate file type
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        logger.warning("Invalid image type: %s", file.content_type)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_IMAGE_TYPES)}"
        )
    
    # Get file extension
    ext = os.path.splitext(file.filename)[1] if file.filename else ".png"
    temp_path = None
    
    try:
        # Save uploaded file
        temp_path = save_upload_file(file, ext)
        
        # Step 1: OCR
        logger.info("Starting OCR processing")
        text = extract_text_from_image(temp_path)
        
        if not text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No Bengali text could be extracted from the image"
            )
        
        # Step 2: Segment text
        segmentation = segment_text(text)
        
        # Step 3: Generate TTS
        logger.info("Generating TTS audio")
        audio_url = generate_audio(segmentation.full_text)
        duration = estimate_duration(segmentation.full_text)
        
        logger.info("Image processing complete")
        
        return ProcessingResponse(
            success=True,
            audio_url=audio_url,
            text=segmentation.full_text,
            segmentation=segmentation,
            duration_seconds=duration,
            message="Image processed successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Image processing failed: %s", str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Processing failed: {str(e)}"
        )
    finally:
        if temp_path:
            cleanup_temp_file(temp_path)


@router.post(
    "/process-pdf",
    response_model=ProcessingResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def process_pdf_endpoint(file: UploadFile = File(...)):
    """
    Process a PDF file: Extract/OCR -> TTS.
    
    Automatically detects if PDF is scanned or text-based.
    Returns audio URL and text segmentation for navigation.
    """
    logger.info("Received PDF upload: %s, type: %s", file.filename, file.content_type)
    
    # Validate file type
    if file.content_type != ALLOWED_PDF_TYPE:
        logger.warning("Invalid PDF type: %s", file.content_type)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Expected: {ALLOWED_PDF_TYPE}"
        )
    
    temp_path = None
    
    try:
        # Save uploaded file
        temp_path = save_upload_file(file, ".pdf")
        
        # Step 1: Process PDF (auto-detects scanned vs text)
        logger.info("Starting PDF processing")
        text, is_scanned = process_pdf(temp_path)
        
        if not text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No Bengali text could be extracted from the PDF"
            )
        
        pdf_type = "scanned" if is_scanned else "text-based"
        logger.info("PDF type: %s, extracted %d characters", pdf_type, len(text))
        
        # Step 2: Segment text
        segmentation = segment_text(text)
        
        # Step 3: Generate TTS
        logger.info("Generating TTS audio")
        audio_url = generate_audio(segmentation.full_text)
        duration = estimate_duration(segmentation.full_text)
        
        logger.info("PDF processing complete")
        
        return ProcessingResponse(
            success=True,
            audio_url=audio_url,
            text=segmentation.full_text,
            segmentation=segmentation,
            duration_seconds=duration,
            message=f"PDF ({pdf_type}) processed successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("PDF processing failed: %s", str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Processing failed: {str(e)}"
        )
    finally:
        if temp_path:
            cleanup_temp_file(temp_path)
