/**
 * BongoSruti - Bengali OCR and TTS Application
 * 
 * Main application component that orchestrates the file upload,
 * processing, and audio playback flow.
 */

import React, { useState, useCallback, useEffect } from 'react';
import FileUpload from './components/FileUpload';
import AudioPlayer from './components/AudioPlayer';
import StartOverlay from './components/StartOverlay';
import { useVoiceAnnouncement, ANNOUNCEMENT_KEYS } from './hooks/useVoiceAnnouncement';
import { useKeyboardControls } from './hooks/useKeyboardControls';
import { processFile } from './utils/api';

// Application states
const STATES = {
  UPLOAD: 'upload',
  PROCESSING: 'processing',
  PLAYING: 'playing',
  ERROR: 'error',
};

function App() {
  const [hasStarted, setHasStarted] = useState(false);
  const [appState, setAppState] = useState(STATES.UPLOAD);
  const [processingProgress, setProcessingProgress] = useState(0);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const { announce, announceKey } = useVoiceAnnouncement();

  // Handle application start
  const handleStart = useCallback(() => {
    setHasStarted(true);
    // Announce app ready after a short delay to ensure audio context is active
    setTimeout(() => {
      announceKey(ANNOUNCEMENT_KEYS.APP_READY);
    }, 500);
  }, [announceKey]);

  // Global keyboard controls
  const handleHelp = useCallback(() => {
    announceKey(ANNOUNCEMENT_KEYS.HELP);
  }, [announceKey]);

  const globalHandlers = {
    HELP: handleHelp,
  };

  useKeyboardControls(globalHandlers, hasStarted);

  // Announce app ready on mount - REMOVED, moved to handleStart
  /*
  useEffect(() => {
    const timer = setTimeout(() => {
      announceKey(ANNOUNCEMENT_KEYS.APP_READY);
    }, 1000);
    
    return () => clearTimeout(timer);
  }, [announceKey]);
  */

  // Handle file upload start
  const handleUploadStart = useCallback(async (file) => {
    setAppState(STATES.PROCESSING);
    setProcessingProgress(0);
    setError(null);

    announceKey(ANNOUNCEMENT_KEYS.PROCESSING);

    try {
      const response = await processFile(file, (progress) => {
        setProcessingProgress(progress);
      });

      if (response.success) {
        setResult(response);
        setAppState(STATES.PLAYING);
        announceKey(ANNOUNCEMENT_KEYS.PROCESSING_COMPLETE);
      } else {
        throw new Error(response.message || 'Processing failed');
      }
    } catch (err) {
      console.error('Processing error:', err);
      setError(err.response?.data?.detail || err.message || 'An error occurred');
      setAppState(STATES.ERROR);
      announceKey(ANNOUNCEMENT_KEYS.ERROR, { message: 'Processing failed' });
    }
  }, [announceKey]);

  // Handle return to upload
  const handleReturn = useCallback(() => {
    setAppState(STATES.UPLOAD);
    setResult(null);
    setError(null);
    setProcessingProgress(0);
    announceKey(ANNOUNCEMENT_KEYS.RETURN_TO_UPLOAD);
  }, [announceKey]);

  return (
    <div className="app">
      {!hasStarted && <StartOverlay onStart={handleStart} />}

      {/* Main content */}
      <main id="main-content" className="main-content" role="main">
        <div className="container">
          {/* Header */}
          <header className="header">
            <h1 className="header__title">BongoSruti</h1>
            <p className="header__subtitle">
              Bengali OCR & Text-to-Speech | Accessibility First
            </p>
          </header>

          {/* Upload State */}
          {appState === STATES.UPLOAD && (
            <FileUpload
              onFileSelect={(file) => console.log('File selected:', file.name)}
              onUploadStart={handleUploadStart}
              announce={announce}
              announceKey={announceKey}
              disabled={false}
            />
          )}

          {/* Processing State */}
          {appState === STATES.PROCESSING && (
            <div className="card" role="status" aria-live="polite">
              <div className="loading">
                <div className="loading__spinner" aria-hidden="true" />
                <p className="loading__text">
                  Processing... {processingProgress > 0 ? `${processingProgress}%` : ''}
                </p>
                <p style={{ color: 'var(--color-text-muted)', fontSize: '0.9rem' }}>
                  Please wait. This may take a moment.
                </p>
              </div>
            </div>
          )}

          {/* Playing State */}
          {appState === STATES.PLAYING && result && (
            <AudioPlayer
              audioUrl={result.audio_url}
              text={result.text}
              segmentation={result.segmentation}
              duration={result.duration_seconds}
              announce={announce}
              announceKey={announceKey}
              onReturn={handleReturn}
            />
          )}

          {/* Error State */}
          {appState === STATES.ERROR && (
            <div className="card">
              <div className="error" role="alert">
                <h2 className="error__title">⚠️ Error</h2>
                <p className="error__message">{error}</p>
              </div>
              <div style={{ marginTop: 'var(--space-4)', textAlign: 'center' }}>
                <button
                  className="btn btn--primary btn--large"
                  onClick={handleReturn}
                  aria-label="Try again"
                >
                  🔄 Try Again
                </button>
              </div>
            </div>
          )}
        </div>
      </main>

      {/* Footer */}
      <footer style={{
        textAlign: 'center',
        padding: 'var(--space-4)',
        color: 'var(--color-text-muted)',
        fontSize: '0.9rem'
      }}>
        <p>
          BongoSruti - Bengali OCR & TTS for visually impaired users
        </p>
        <p style={{ marginTop: 'var(--space-2)' }}>
          Fully keyboard accessible | Press <kbd>H</kbd> for help
        </p>
      </footer>
    </div>
  );
}

export default App;
