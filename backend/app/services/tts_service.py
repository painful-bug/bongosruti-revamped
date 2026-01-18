"""
Text-to-Speech service using gTTS.

Converts Bengali text to MP3 audio files.
"""

import uuid
from pathlib import Path
from gtts import gTTS
from app.logging_config import get_logger
from app.config import TTS_LANG, TTS_SLOW, AUDIO_DIR

logger = get_logger(__name__)


def generate_audio(text: str, filename: str = None) -> str:
    """
    Generate MP3 audio from Bengali text using gTTS.
    
    Args:
        text: Bengali text to convert to speech
        filename: Optional filename (without extension). If not provided,
                  a UUID will be generated.
                  
    Returns:
        Path to the generated audio file (relative to static dir)
        
    Raises:
        ValueError: If text is empty or TTS fails
    """
    if not text or not text.strip():
        logger.error("Cannot generate audio from empty text")
        raise ValueError("Cannot generate audio from empty text")
    
    # Generate filename if not provided
    if not filename:
        filename = str(uuid.uuid4())
    
    # Full path for audio file
    audio_filename = f"{filename}.mp3"
    audio_path = AUDIO_DIR / audio_filename
    
    logger.info("Generating TTS audio for %d characters", len(text))
    logger.debug("Output path: %s", audio_path)
    
    try:
        # Create gTTS object
        tts = gTTS(text=text, lang=TTS_LANG, slow=TTS_SLOW)
        
        # Save to file
        tts.save(str(audio_path))
        
        # Verify file was created
        if not audio_path.exists():
            raise ValueError("Audio file was not created")
        
        file_size = audio_path.stat().st_size
        logger.info("Audio generated successfully: %s (%.2f KB)", audio_filename, file_size / 1024)
        
        # Return the relative path for URL construction
        return f"/static/audio/{audio_filename}"
        
    except Exception as e:
        logger.error("TTS generation failed: %s", str(e), exc_info=True)
        raise ValueError(f"TTS generation failed: {str(e)}")


def estimate_duration(text: str, slow: bool = TTS_SLOW) -> float:
    """
    Estimate audio duration based on text length.
    
    gTTS Bengali typically speaks at:
    - Normal speed: ~10-12 characters per second
    - Slow speed: ~6-8 characters per second
    
    Args:
        text: Text to estimate
        slow: Whether slow mode is used
        
    Returns:
        Estimated duration in seconds
    """
    chars_per_second = 7.0 if slow else 11.0
    duration = len(text) / chars_per_second
    return round(duration, 2)


def cleanup_audio(filename: str) -> bool:
    """
    Delete an audio file.
    
    Args:
        filename: Audio filename to delete
        
    Returns:
        True if deleted, False otherwise
    """
    try:
        audio_path = AUDIO_DIR / filename
        if audio_path.exists():
            audio_path.unlink()
            logger.info("Deleted audio file: %s", filename)
            return True
        return False
    except Exception as e:
        logger.error("Failed to delete audio file %s: %s", filename, str(e))
        return False
