/**
 * FileUpload Component
 * 
 * Accessible file upload component with:
 * - Keyboard activation (Enter/Space)
 * - Drag and drop support
 * - Voice announcements at each step
 */

import React, { useState, useRef, useCallback } from 'react';
import { ANNOUNCEMENT_KEYS } from '../hooks/useVoiceAnnouncement';

const ACCEPTED_TYPES = '.png,.jpg,.jpeg,.tiff,.bmp,.pdf';
const ACCEPTED_MIME = [
  'image/png',
  'image/jpeg',
  'image/jpg',
  'image/tiff',
  'image/bmp',
  'application/pdf',
];

const FileUpload = ({ onFileSelect, onUploadStart, announce, announceKey, disabled }) => {
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const inputRef = useRef(null);
  
  // Handle file selection
  const handleFile = useCallback((file) => {
    if (!file) return;
    
    // Validate file type
    if (!ACCEPTED_MIME.includes(file.type)) {
      if (announceKey) {
        announceKey(ANNOUNCEMENT_KEYS.INVALID_FILE);
      } else if (announce) {
        announce('Invalid file type. Please select an image or PDF file.');
      }
      return;
    }
    
    setSelectedFile(file);
    
    // Announce file selection
    if (announceKey) {
      announceKey(ANNOUNCEMENT_KEYS.FILE_SELECTED, { filename: file.name });
    } else if (announce) {
      announce(`File selected: ${file.name}. Press Enter to start processing.`);
    }
    
    if (onFileSelect) {
      onFileSelect(file);
    }
  }, [announce, announceKey, onFileSelect]);
  
  // Handle input change
  const handleInputChange = (event) => {
    const file = event.target.files?.[0];
    handleFile(file);
  };
  
  // Handle click/keyboard activation
  const handleClick = () => {
    if (disabled) {
      if (announce) announce('Processing in progress. Please wait.');
      return;
    }
    inputRef.current?.click();
  };
  
  // Handle keyboard events
  const handleKeyDown = (event) => {
    if (disabled) return;
    
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      
      if (selectedFile) {
        // If file is already selected, start upload
        if (announceKey) {
          announceKey(ANNOUNCEMENT_KEYS.PROCESSING);
        }
        if (onUploadStart) {
          onUploadStart(selectedFile);
        }
      } else {
        // Open file picker
        inputRef.current?.click();
      }
    }
  };
  
  // Drag and drop handlers
  const handleDragEnter = (event) => {
    event.preventDefault();
    event.stopPropagation();
    if (!disabled) {
      setIsDragging(true);
    }
  };
  
  const handleDragLeave = (event) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);
  };
  
  const handleDragOver = (event) => {
    event.preventDefault();
    event.stopPropagation();
  };
  
  const handleDrop = (event) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);
    
    if (disabled) {
      if (announce) announce('Processing in progress. Please wait.');
      return;
    }
    
    const file = event.dataTransfer.files?.[0];
    if (file) {
      handleFile(file);
    }
  };
  
  return (
    <div className="card">
      <div
        className={`upload-zone ${isDragging ? 'upload-zone--dragging' : ''}`}
        onClick={handleClick}
        onKeyDown={handleKeyDown}
        onDragEnter={handleDragEnter}
        onDragLeave={handleDragLeave}
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        tabIndex={0}
        role="button"
        aria-label={
          selectedFile
            ? `Selected file: ${selectedFile.name}. Press Enter to start processing.`
            : 'Click or press Enter to upload a file. Images and PDF files are accepted.'
        }
        aria-disabled={disabled}
      >
        <input
          ref={inputRef}
          type="file"
          accept={ACCEPTED_TYPES}
          onChange={handleInputChange}
          className="upload-zone__input"
          aria-hidden="true"
          tabIndex={-1}
        />
        
        <div className="upload-zone__icon" aria-hidden="true">
          {selectedFile ? '📄' : '📁'}
        </div>
        
        <div className="upload-zone__text">
          {selectedFile ? (
            <>
              <strong>{selectedFile.name}</strong>
              <br />
              <span style={{ fontSize: '0.9em', color: 'var(--color-text-secondary)' }}>
                Press Enter to start processing
              </span>
            </>
          ) : (
            'Upload Image or PDF'
          )}
        </div>
        
        {!selectedFile && (
          <div className="upload-zone__hint">
            Drag and drop a file with Bengali text, or click to browse
            <br />
            <small>Supported: PNG, JPEG, TIFF, BMP, PDF</small>
          </div>
        )}
      </div>
      
      {selectedFile && (
        <div style={{ marginTop: 'var(--space-4)', textAlign: 'center' }}>
          <button
            className="btn btn--primary btn--large"
            onClick={() => onUploadStart && onUploadStart(selectedFile)}
            disabled={disabled}
            aria-label="Start processing"
          >
            🎯 Start Processing
          </button>
        </div>
      )}
    </div>
  );
};

export default FileUpload;
