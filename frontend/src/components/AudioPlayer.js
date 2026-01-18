/**
 * AudioPlayer Component
 * 
 * Accessible audio player with:
 * - Full keyboard control
 * - Word/sentence navigation
 * - Speed control
 * - Voice announcements for all actions (English via gTTS)
 */

import React, { useState, useRef, useEffect, useCallback } from 'react';
import { useKeyboardControls, getNextSpeed, getPrevSpeed, DEFAULT_SPEED } from '../hooks/useKeyboardControls';
import { ANNOUNCEMENT_KEYS } from '../hooks/useVoiceAnnouncement';
import { getAudioUrl } from '../utils/api';
import KeyboardHelp from './KeyboardHelp';

const AudioPlayer = ({ 
  audioUrl, 
  text, 
  segmentation, 
  duration,
  announce,
  announceKey,
  onReturn 
}) => {
  const audioRef = useRef(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [speed, setSpeed] = useState(DEFAULT_SPEED);
  const [currentWordIndex, setCurrentWordIndex] = useState(0);
  const [showHelp, setShowHelp] = useState(true);
  
  const { words = [], sentences = [] } = segmentation || {};
  
  // Format time as mm:ss
  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };
  
  // Play/Pause toggle
  const togglePlayPause = useCallback(() => {
    if (!audioRef.current) return;
    
    if (isPlaying) {
      audioRef.current.pause();
      if (announceKey) announceKey(ANNOUNCEMENT_KEYS.PAUSED);
    } else {
      audioRef.current.play();
      if (announceKey) announceKey(ANNOUNCEMENT_KEYS.PLAYING);
    }
  }, [isPlaying, announceKey]);
  
  // Navigate to next word
  const goToNextWord = useCallback(() => {
    if (currentWordIndex < words.length - 1) {
      const nextIndex = currentWordIndex + 1;
      setCurrentWordIndex(nextIndex);
      
      const word = words[nextIndex];
      if (word && audioRef.current && word.start_time !== null) {
        audioRef.current.currentTime = word.start_time;
      }
      // Announce the word itself
      if (announce) announce(word?.text || 'Next word');
    } else {
      if (announceKey) announceKey(ANNOUNCEMENT_KEYS.END_OF_CONTENT);
    }
  }, [currentWordIndex, words, announce, announceKey]);
  
  // Navigate to previous word
  const goToPrevWord = useCallback(() => {
    if (currentWordIndex > 0) {
      const prevIndex = currentWordIndex - 1;
      setCurrentWordIndex(prevIndex);
      
      const word = words[prevIndex];
      if (word && audioRef.current && word.start_time !== null) {
        audioRef.current.currentTime = word.start_time;
      }
      if (announce) announce(word?.text || 'Previous word');
    } else {
      if (announceKey) announceKey(ANNOUNCEMENT_KEYS.START_OF_CONTENT);
    }
  }, [currentWordIndex, words, announce, announceKey]);
  
  // Navigate to next sentence
  const goToNextSentence = useCallback(() => {
    const currentSentence = sentences.find(
      s => currentWordIndex >= s.word_start_index && currentWordIndex <= s.word_end_index
    );
    const currentSentenceIndex = currentSentence ? sentences.indexOf(currentSentence) : -1;
    
    if (currentSentenceIndex < sentences.length - 1) {
      const nextSentence = sentences[currentSentenceIndex + 1];
      setCurrentWordIndex(nextSentence.word_start_index);
      
      if (audioRef.current && nextSentence.start_time !== null) {
        audioRef.current.currentTime = nextSentence.start_time;
      }
      
      if (announceKey) announceKey(ANNOUNCEMENT_KEYS.NEXT_SENTENCE);
    } else {
      if (announceKey) announceKey(ANNOUNCEMENT_KEYS.END_OF_CONTENT);
    }
  }, [currentWordIndex, sentences, announceKey]);
  
  // Navigate to previous sentence
  const goToPrevSentence = useCallback(() => {
    const currentSentence = sentences.find(
      s => currentWordIndex >= s.word_start_index && currentWordIndex <= s.word_end_index
    );
    const currentSentenceIndex = currentSentence ? sentences.indexOf(currentSentence) : 0;
    
    if (currentSentenceIndex > 0) {
      const prevSentence = sentences[currentSentenceIndex - 1];
      setCurrentWordIndex(prevSentence.word_start_index);
      
      if (audioRef.current && prevSentence.start_time !== null) {
        audioRef.current.currentTime = prevSentence.start_time;
      }
      
      if (announceKey) announceKey(ANNOUNCEMENT_KEYS.PREV_SENTENCE);
    } else {
      if (announceKey) announceKey(ANNOUNCEMENT_KEYS.START_OF_CONTENT);
    }
  }, [currentWordIndex, sentences, announceKey]);
  
  // Increase speed
  const speedUp = useCallback(() => {
    const newSpeed = getNextSpeed(speed);
    setSpeed(newSpeed);
    if (audioRef.current) {
      audioRef.current.playbackRate = newSpeed;
    }
    if (announceKey) announceKey(ANNOUNCEMENT_KEYS.SPEED_CHANGE, { speed: newSpeed });
  }, [speed, announceKey]);
  
  // Decrease speed
  const speedDown = useCallback(() => {
    const newSpeed = getPrevSpeed(speed);
    setSpeed(newSpeed);
    if (audioRef.current) {
      audioRef.current.playbackRate = newSpeed;
    }
    if (announceKey) announceKey(ANNOUNCEMENT_KEYS.SPEED_CHANGE, { speed: newSpeed });
  }, [speed, announceKey]);
  
  // Show help
  const showHelpHandler = useCallback(() => {
    setShowHelp(true);
    if (announceKey) announceKey(ANNOUNCEMENT_KEYS.HELP);
  }, [announceKey]);
  
  // Return to upload
  const returnToUpload = useCallback(() => {
    if (announceKey) announceKey(ANNOUNCEMENT_KEYS.RETURN_TO_UPLOAD);
    if (audioRef.current) {
      audioRef.current.pause();
    }
    if (onReturn) {
      onReturn();
    }
  }, [announceKey, onReturn]);
  
  // Keyboard handlers
  const keyboardHandlers = {
    PLAY_PAUSE: togglePlayPause,
    NEXT_WORD: goToNextWord,
    PREV_WORD: goToPrevWord,
    NEXT_SENTENCE: goToNextSentence,
    PREV_SENTENCE: goToPrevSentence,
    SPEED_UP: speedUp,
    SPEED_DOWN: speedDown,
    HELP: showHelpHandler,
    RETURN_TO_UPLOAD: returnToUpload,
  };
  
  useKeyboardControls(keyboardHandlers, true);
  
  // Audio event handlers
  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;
    
    const handlePlay = () => setIsPlaying(true);
    const handlePause = () => setIsPlaying(false);
    const handleTimeUpdate = () => setCurrentTime(audio.currentTime);
    const handleEnded = () => {
      setIsPlaying(false);
      if (announceKey) announceKey(ANNOUNCEMENT_KEYS.AUDIO_ENDED);
    };
    
    audio.addEventListener('play', handlePlay);
    audio.addEventListener('pause', handlePause);
    audio.addEventListener('timeupdate', handleTimeUpdate);
    audio.addEventListener('ended', handleEnded);
    
    return () => {
      audio.removeEventListener('play', handlePlay);
      audio.removeEventListener('pause', handlePause);
      audio.removeEventListener('timeupdate', handleTimeUpdate);
      audio.removeEventListener('ended', handleEnded);
    };
  }, [announceKey]);
  
  // Update word index based on current time
  useEffect(() => {
    if (!words.length) return;
    
    const currentWord = words.find(
      (w, i) => {
        const nextWord = words[i + 1];
        const startTime = w.start_time || 0;
        const endTime = nextWord?.start_time || duration || Infinity;
        return currentTime >= startTime && currentTime < endTime;
      }
    );
    
    if (currentWord) {
      setCurrentWordIndex(currentWord.index);
    }
  }, [currentTime, words, duration]);
  
  const progress = duration ? (currentTime / duration) * 100 : 0;
  
  return (
    <div className="audio-player card">
      {/* Hidden audio element */}
      <audio
        ref={audioRef}
        src={getAudioUrl(audioUrl)}
        preload="metadata"
      />
      
      {/* Main controls */}
      <div className="audio-player__controls">
        {/* Play/Pause button */}
        <div className="audio-player__main">
          <button
            className="btn btn--primary audio-player__play-btn"
            onClick={togglePlayPause}
            aria-label={isPlaying ? 'Pause' : 'Play'}
          >
            {isPlaying ? '⏸️' : '▶️'}
          </button>
        </div>
        
        {/* Progress bar */}
        <div 
          className="audio-player__progress"
          role="progressbar"
          aria-valuenow={Math.round(progress)}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label="Audio progress"
        >
          <div 
            className="audio-player__progress-bar"
            style={{ width: `${progress}%` }}
          />
        </div>
        
        {/* Time display */}
        <div className="audio-player__time">
          <span>{formatTime(currentTime)}</span>
          <span>{formatTime(duration || 0)}</span>
        </div>
        
        {/* Speed control */}
        <div className="audio-player__speed">
          <button
            className="btn btn--secondary"
            onClick={speedDown}
            aria-label="Decrease speed"
          >
            −
          </button>
          <span className="audio-player__speed-value" aria-live="polite">
            {speed}x
          </span>
          <button
            className="btn btn--secondary"
            onClick={speedUp}
            aria-label="Increase speed"
          >
            +
          </button>
        </div>
        
        {/* Navigation buttons */}
        <div style={{ display: 'flex', justifyContent: 'center', gap: 'var(--space-3)', flexWrap: 'wrap' }}>
          <button className="btn btn--secondary" onClick={goToPrevSentence} aria-label="Previous sentence">
            ⏮️ Sentence
          </button>
          <button className="btn btn--secondary" onClick={goToPrevWord} aria-label="Previous word">
            ◀️ Word
          </button>
          <button className="btn btn--secondary" onClick={goToNextWord} aria-label="Next word">
            Word ▶️
          </button>
          <button className="btn btn--secondary" onClick={goToNextSentence} aria-label="Next sentence">
            Sentence ⏭️
          </button>
        </div>
      </div>
      
      {/* Text display with current word highlight */}
      <div className="text-display" role="region" aria-label="Extracted text">
        <div className="text-display__content">
          {words.map((word, index) => (
            <span
              key={index}
              className={`text-display__word ${index === currentWordIndex ? 'text-display__word--active' : ''}`}
            >
              {word.text}{' '}
            </span>
          ))}
        </div>
      </div>
      
      {/* Keyboard help */}
      <KeyboardHelp visible={showHelp} />
      
      {/* Return button */}
      <div style={{ marginTop: 'var(--space-4)', textAlign: 'center' }}>
        <button
          className="btn btn--secondary"
          onClick={returnToUpload}
          aria-label="Return to upload"
        >
          ← Upload New File
        </button>
      </div>
    </div>
  );
};

export default AudioPlayer;
