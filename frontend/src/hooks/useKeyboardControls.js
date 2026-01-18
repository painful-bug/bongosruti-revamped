/**
 * Keyboard Controls Hook
 * 
 * Provides global keyboard handling for audio player controls.
 */

import { useEffect, useCallback } from 'react';

/**
 * Key mappings for audio controls
 */
export const KEY_ACTIONS = {
  ' ': 'PLAY_PAUSE',           // Space - play/pause
  '.': 'NEXT_WORD',            // Period - next word
  ',': 'PREV_WORD',            // Comma - previous word
  'ArrowRight': 'NEXT_SENTENCE', // Right arrow - next sentence
  'ArrowLeft': 'PREV_SENTENCE',  // Left arrow - previous sentence
  '+': 'SPEED_UP',             // Plus - increase speed
  '=': 'SPEED_UP',             // Equals (for + without shift)
  '-': 'SPEED_DOWN',           // Minus - decrease speed
  'h': 'HELP',                 // H - help
  'H': 'HELP',
  'Escape': 'RETURN_TO_UPLOAD', // Escape - return to upload
};

/**
 * Custom hook for global keyboard controls
 * 
 * @param {Object} handlers - Object containing handler functions for each action
 * @param {boolean} enabled - Whether keyboard controls are enabled
 */
export const useKeyboardControls = (handlers, enabled = true) => {
  const handleKeyDown = useCallback((event) => {
    if (!enabled) return;
    
    // Don't capture keyboard if user is in an input field
    if (
      event.target.tagName === 'INPUT' ||
      event.target.tagName === 'TEXTAREA' ||
      event.target.isContentEditable
    ) {
      return;
    }
    
    const action = KEY_ACTIONS[event.key];
    
    if (action && handlers[action]) {
      // Prevent default browser behavior
      event.preventDefault();
      event.stopPropagation();
      
      // Execute the handler
      handlers[action](event);
    }
  }, [handlers, enabled]);
  
  useEffect(() => {
    if (enabled) {
      window.addEventListener('keydown', handleKeyDown);
      return () => window.removeEventListener('keydown', handleKeyDown);
    }
  }, [handleKeyDown, enabled]);
};

/**
 * Speed step constants
 */
export const SPEED_STEPS = [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0];
export const DEFAULT_SPEED = 1.0;

/**
 * Get next speed value
 */
export const getNextSpeed = (currentSpeed) => {
  const currentIndex = SPEED_STEPS.indexOf(currentSpeed);
  if (currentIndex < SPEED_STEPS.length - 1) {
    return SPEED_STEPS[currentIndex + 1];
  }
  return currentSpeed;
};

/**
 * Get previous speed value
 */
export const getPrevSpeed = (currentSpeed) => {
  const currentIndex = SPEED_STEPS.indexOf(currentSpeed);
  if (currentIndex > 0) {
    return SPEED_STEPS[currentIndex - 1];
  }
  return currentSpeed;
};

export default useKeyboardControls;
