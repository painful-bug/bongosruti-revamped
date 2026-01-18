/**
 * KeyboardHelp Component
 * 
 * Displays keyboard shortcuts for the audio player.
 */

import React from 'react';

const SHORTCUTS = [
  { key: 'Space', action: 'Play / Pause', keyDisplay: '␣' },
  { key: '.', action: 'Next word', keyDisplay: '.' },
  { key: ',', action: 'Previous word', keyDisplay: ',' },
  { key: '→', action: 'Next sentence', keyDisplay: '→' },
  { key: '←', action: 'Previous sentence', keyDisplay: '←' },
  { key: '+', action: 'Speed up', keyDisplay: '+' },
  { key: '-', action: 'Slow down', keyDisplay: '-' },
  { key: 'H', action: 'Help', keyDisplay: 'H' },
  { key: 'Esc', action: 'Go back', keyDisplay: 'Esc' },
];

const KeyboardHelp = ({ visible = true }) => {
  if (!visible) return null;
  
  return (
    <div 
      className="keyboard-help"
      role="region"
      aria-label="Keyboard shortcuts"
    >
      <h3 className="keyboard-help__title">
        ⌨️ Keyboard Shortcuts
      </h3>
      
      <ul className="keyboard-help__list">
        {SHORTCUTS.map(({ key, action, keyDisplay }) => (
          <li key={key} className="keyboard-help__item">
            <kbd className="keyboard-help__key" aria-label={key}>
              {keyDisplay}
            </kbd>
            <span>{action}</span>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default KeyboardHelp;
