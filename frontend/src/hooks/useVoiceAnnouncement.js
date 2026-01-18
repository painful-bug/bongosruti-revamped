/**
 * Voice Announcement Hook
 * 
 * Provides voice announcements using gTTS via backend API.
 * Announcements are in English for accessibility.
 */

import { useCallback, useRef } from 'react';

// Pre-defined announcement keys matching backend
export const ANNOUNCEMENT_KEYS = {
  APP_READY: 'app_ready',
  UPLOAD_PROMPT: 'upload_prompt',
  FILE_SELECTED: 'file_selected',
  PROCESSING: 'processing',
  PROCESSING_COMPLETE: 'processing_complete',
  PLAYING: 'playing',
  PAUSED: 'paused',
  AUDIO_ENDED: 'audio_ended',
  NEXT_WORD: 'next_word',
  PREV_WORD: 'prev_word',
  NEXT_SENTENCE: 'next_sentence',
  PREV_SENTENCE: 'prev_sentence',
  END_OF_CONTENT: 'end_of_content',
  START_OF_CONTENT: 'start_of_content',
  SPEED_CHANGE: 'speed_change',
  HELP: 'help',
  ERROR: 'error',
  NO_TEXT_FOUND: 'no_text_found',
  RETURN_TO_UPLOAD: 'return_to_upload',
  INVALID_FILE: 'invalid_file',
};

// English text fallbacks (used when backend is unavailable)
const FALLBACK_TEXT = {
  app_ready: 'BongoSruti is ready. Press Enter to upload a file.',
  upload_prompt: 'Press Enter to upload a file.',
  file_selected: 'File selected. Press Enter to start processing.',
  processing: 'Processing file. Please wait.',
  processing_complete: 'Processing complete. Press Space to play. Press H for help.',
  playing: 'Playing',
  paused: 'Paused',
  audio_ended: 'Audio ended.',
  next_word: 'Next word',
  prev_word: 'Previous word',
  next_sentence: 'Next sentence',
  prev_sentence: 'Previous sentence',
  end_of_content: 'End of content',
  start_of_content: 'Start of content',
  speed_change: 'Speed changed',
  help: 'Press Space to play. Period for next word. Comma for previous word. Arrow keys for sentences. Plus and minus for speed. Escape to go back.',
  error: 'An error occurred',
  no_text_found: 'No text found',
  return_to_upload: 'Returning to upload',
  invalid_file: 'Invalid file type',
};

/**
 * Custom hook for voice announcements via gTTS backend
 */
export const useVoiceAnnouncement = () => {
  const audioRef = useRef(null);
  const pendingRef = useRef(null);
  
  /**
   * Play an audio file
   */
  const playAudio = useCallback((audioUrl) => {
    return new Promise((resolve, reject) => {
      // Cancel any pending audio
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current = null;
      }
      
      const audio = new Audio(audioUrl);
      audioRef.current = audio;
      
      audio.onended = () => {
        audioRef.current = null;
        resolve();
      };
      
      audio.onerror = (e) => {
        audioRef.current = null;
        reject(e);
      };
      
      audio.play().catch(reject);
    });
  }, []);
  
  /**
   * Announce using a pre-defined key
   */
  const announceKey = useCallback(async (key, params = {}) => {
    try {
      // Build query string
      const queryParams = new URLSearchParams();
      if (params.filename) queryParams.set('filename', params.filename);
      if (params.speed) queryParams.set('speed', params.speed);
      if (params.message) queryParams.set('message', params.message);
      
      const queryString = queryParams.toString();
      const url = `/api/announce/${key}${queryString ? '?' + queryString : ''}`;
      
      const response = await fetch(url);
      
      if (response.ok) {
        const data = await response.json();
        await playAudio(data.audio_url);
      } else {
        // Fallback to console log if API fails
        console.log('Announcement:', FALLBACK_TEXT[key] || key);
      }
    } catch (error) {
      console.error('Announcement failed:', error);
      // Silent fallback - log to console
      console.log('Announcement:', FALLBACK_TEXT[key] || key);
    }
  }, [playAudio]);
  
  /**
   * Announce custom text
   */
  const announce = useCallback(async (text) => {
    if (!text || !text.trim()) return;
    
    try {
      const response = await fetch(`/api/announce?text=${encodeURIComponent(text)}`, {
        method: 'POST',
      });
      
      if (response.ok) {
        const data = await response.json();
        await playAudio(data.audio_url);
      } else {
        console.log('Announcement:', text);
      }
    } catch (error) {
      console.error('Announcement failed:', error);
      console.log('Announcement:', text);
    }
  }, [playAudio]);
  
  /**
   * Cancel any ongoing announcement
   */
  const cancelAnnouncement = useCallback(() => {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current = null;
    }
  }, []);
  
  /**
   * Check if currently announcing
   */
  const isSpeaking = useCallback(() => {
    return audioRef.current && !audioRef.current.paused;
  }, []);
  
  /**
   * Announce help (all shortcuts)
   */
  const announceHelp = useCallback(() => {
    announceKey(ANNOUNCEMENT_KEYS.HELP);
  }, [announceKey]);
  
  return {
    announce,
    announceKey,
    cancelAnnouncement,
    isSpeaking,
    announceHelp,
    ANNOUNCEMENT_KEYS,
  };
};

export default useVoiceAnnouncement;
