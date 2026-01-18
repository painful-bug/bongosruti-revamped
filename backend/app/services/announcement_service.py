"""
Voice announcement service using gTTS.

Generates English voice announcements for accessibility.
"""

import uuid
import os
from pathlib import Path
from gtts import gTTS
from app.logging_config import get_logger
from app.config import AUDIO_DIR

logger = get_logger(__name__)

# Directory for announcement audio files
ANNOUNCEMENT_DIR = AUDIO_DIR / "announcements"
ANNOUNCEMENT_DIR.mkdir(exist_ok=True)


def generate_announcement(text: str, filename: str = None) -> str:
    """
    Generate an English voice announcement using gTTS.
    
    Args:
        text: English text to announce
        filename: Optional filename (without extension)
        
    Returns:
        URL path to the generated audio file
    """
    if not text or not text.strip():
        logger.warning("Empty announcement text")
        return ""
    
    # Generate filename if not provided
    if not filename:
        filename = str(uuid.uuid4())
    
    audio_filename = f"{filename}.mp3"
    audio_path = ANNOUNCEMENT_DIR / audio_filename
    
    logger.debug("Generating announcement: %s", text[:50])
    
    try:
        # Generate English TTS
        tts = gTTS(text=text, lang='en', slow=False)
        tts.save(str(audio_path))
        
        return f"/static/audio/announcements/{audio_filename}"
        
    except Exception as e:
        logger.error("Announcement generation failed: %s", str(e))
        return ""


def cleanup_old_announcements(max_age_minutes: int = 30) -> int:
    """
    Clean up old announcement files.
    
    Args:
        max_age_minutes: Delete files older than this
        
    Returns:
        Number of files deleted
    """
    import time
    
    deleted = 0
    current_time = time.time()
    max_age_seconds = max_age_minutes * 60
    
    try:
        for file_path in ANNOUNCEMENT_DIR.glob("*.mp3"):
            file_age = current_time - file_path.stat().st_mtime
            if file_age > max_age_seconds:
                file_path.unlink()
                deleted += 1
    except Exception as e:
        logger.error("Cleanup failed: %s", str(e))
    
    if deleted > 0:
        logger.info("Cleaned up %d old announcement files", deleted)
    
    return deleted


# Pre-defined announcements for common actions
ANNOUNCEMENTS = {
    # Application states
    "app_ready": "BongoSruti is ready. Press Enter to upload a file.",
    "upload_prompt": "Press Enter to upload a file, or drag and drop a file here.",
    
    # File operations
    "file_selected": "File selected: {filename}. Press Enter to start processing.",
    "processing": "Processing file. Please wait.",
    "processing_complete": "Processing complete. Press Space to play audio. Press H for help.",
    
    # Playback
    "playing": "Playing",
    "paused": "Paused",
    "audio_ended": "Audio playback ended.",
    
    # Navigation
    "next_word": "Next word",
    "prev_word": "Previous word", 
    "next_sentence": "Next sentence",
    "prev_sentence": "Previous sentence",
    "end_of_content": "End of content",
    "start_of_content": "Start of content",
    
    # Speed
    "speed_change": "Speed: {speed}x",
    
    # Help
    "help": "Keyboard shortcuts: Space to play or pause. Period for next word. Comma for previous word. Right arrow for next sentence. Left arrow for previous sentence. Plus to speed up. Minus to slow down. Escape to go back.",
    
    # Errors
    "error": "An error occurred: {message}",
    "no_text_found": "No Bengali text could be extracted from the file.",
    
    # Navigation
    "return_to_upload": "Returning to upload screen.",
    
    # File types
    "invalid_file": "Invalid file type. Please upload an image or PDF file.",
}


def get_announcement_text(key: str, **kwargs) -> str:
    """
    Get announcement text by key with optional formatting.
    
    Args:
        key: Announcement key
        **kwargs: Format arguments
        
    Returns:
        Formatted announcement text
    """
    text = ANNOUNCEMENTS.get(key, "")
    if text and kwargs:
        try:
            text = text.format(**kwargs)
        except KeyError:
            pass
    return text
