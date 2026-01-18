"""
Pydantic schemas for API request/response models.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class WordSegment(BaseModel):
    """Represents a single word with its position."""
    text: str
    index: int
    start_time: Optional[float] = None  # Approximate start time in seconds
    end_time: Optional[float] = None    # Approximate end time in seconds


class SentenceSegment(BaseModel):
    """Represents a sentence with its position."""
    text: str
    index: int
    word_start_index: int  # Index of first word in this sentence
    word_end_index: int    # Index of last word in this sentence
    start_time: Optional[float] = None
    end_time: Optional[float] = None


class TextSegmentation(BaseModel):
    """Complete text segmentation with words and sentences."""
    words: List[WordSegment]
    sentences: List[SentenceSegment]
    total_words: int
    total_sentences: int
    full_text: str


class ProcessingResponse(BaseModel):
    """Response from OCR + TTS processing."""
    success: bool
    audio_url: str = Field(description="URL to the generated audio file")
    text: str = Field(description="Extracted Bengali text")
    segmentation: TextSegmentation
    duration_seconds: Optional[float] = Field(
        None, 
        description="Approximate audio duration"
    )
    message: str = Field(default="", description="Status message")


class ErrorResponse(BaseModel):
    """Error response model."""
    success: bool = False
    error: str
    detail: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "healthy"
    version: str = "1.0.0"
    services: dict = Field(
        default_factory=lambda: {
            "ocr": "tesseract",
            "tts": "gtts",
            "pdf": "pymupdf"
        }
    )
