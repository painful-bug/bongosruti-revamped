"""
Bengali text segmentation service.

Segments Bengali text into words and sentences with timing estimates.
"""

import re
from typing import List, Tuple
from app.logging_config import get_logger
from app.models.schemas import WordSegment, SentenceSegment, TextSegmentation
from app.config import BENGALI_SENTENCE_DELIMITERS

logger = get_logger(__name__)

# Average speaking rate for Bengali (characters per second)
# gTTS Bengali speaks at approximately 10-12 characters per second
CHARS_PER_SECOND = 11.0


def clean_text(text: str) -> str:
    """
    Clean and normalize Bengali text.
    
    Args:
        text: Raw OCR or extracted text
        
    Returns:
        Cleaned text with normalized whitespace
    """
    if not text:
        return ""
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove any non-printable characters except Bengali range
    # Bengali Unicode range: \u0980-\u09FF
    # Also keep basic punctuation and numbers
    text = re.sub(r'[^\u0980-\u09FF\s।!?,.০-৯0-9\-\(\)]', '', text)
    
    return text.strip()


def split_into_sentences(text: str) -> List[str]:
    """
    Split Bengali text into sentences.
    
    Uses Bengali danda (।) and other punctuation as delimiters.
    
    Args:
        text: Bengali text
        
    Returns:
        List of sentences
    """
    if not text:
        return []
    
    # Split on Bengali danda, question mark, exclamation
    sentences = re.split(BENGALI_SENTENCE_DELIMITERS, text)
    
    # Clean and filter empty sentences
    sentences = [s.strip() for s in sentences if s.strip()]
    
    logger.debug("Split text into %d sentences", len(sentences))
    return sentences


def split_into_words(text: str) -> List[str]:
    """
    Split Bengali text into words.
    
    Args:
        text: Bengali text
        
    Returns:
        List of words
    """
    if not text:
        return []
    
    words = text.split()
    words = [w.strip() for w in words if w.strip()]
    
    logger.debug("Split text into %d words", len(words))
    return words


def estimate_timing(text: str, offset: float = 0.0) -> Tuple[float, float]:
    """
    Estimate start and end time for a piece of text.
    
    Args:
        text: Text to estimate timing for
        offset: Starting offset in seconds
        
    Returns:
        Tuple of (start_time, end_time) in seconds
    """
    duration = len(text) / CHARS_PER_SECOND
    return offset, offset + duration


def segment_text(text: str) -> TextSegmentation:
    """
    Segment Bengali text into words and sentences with timing estimates.
    
    Args:
        text: Bengali text to segment
        
    Returns:
        TextSegmentation with words, sentences, and timing
    """
    logger.info("Segmenting text of length %d", len(text))
    
    # Clean the text
    cleaned_text = clean_text(text)
    
    if not cleaned_text:
        logger.warning("Empty text after cleaning")
        return TextSegmentation(
            words=[],
            sentences=[],
            total_words=0,
            total_sentences=0,
            full_text=""
        )
    
    # Split into sentences and words
    sentences = split_into_sentences(cleaned_text)
    all_words = split_into_words(cleaned_text)
    
    # Create word segments with timing
    word_segments: List[WordSegment] = []
    current_time = 0.0
    
    for i, word in enumerate(all_words):
        start_time, end_time = estimate_timing(word, current_time)
        word_segments.append(WordSegment(
            text=word,
            index=i,
            start_time=round(start_time, 2),
            end_time=round(end_time, 2)
        ))
        current_time = end_time + 0.1  # Small pause between words
    
    # Create sentence segments
    sentence_segments: List[SentenceSegment] = []
    word_index = 0
    
    for i, sentence in enumerate(sentences):
        sentence_words = split_into_words(sentence)
        word_start = word_index
        word_end = word_index + len(sentence_words) - 1
        
        # Get timing from word segments
        start_time = word_segments[word_start].start_time if word_start < len(word_segments) else 0.0
        end_time = word_segments[min(word_end, len(word_segments) - 1)].end_time if word_segments else 0.0
        
        sentence_segments.append(SentenceSegment(
            text=sentence,
            index=i,
            word_start_index=word_start,
            word_end_index=word_end,
            start_time=start_time,
            end_time=end_time
        ))
        
        word_index = word_end + 1
    
    logger.info(
        "Segmentation complete: %d words, %d sentences",
        len(word_segments),
        len(sentence_segments)
    )
    
    return TextSegmentation(
        words=word_segments,
        sentences=sentence_segments,
        total_words=len(word_segments),
        total_sentences=len(sentence_segments),
        full_text=cleaned_text
    )
