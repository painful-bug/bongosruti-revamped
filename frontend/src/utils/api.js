/**
 * API Client
 * 
 * Handles communication with the FastAPI backend.
 */

import axios from 'axios';

// Create axios instance with base URL - no timeout for large file processing
const api = axios.create({
  baseURL: '/api',
  // No timeout - large PDFs can take a very long time to process
});

/**
 * Process an image file with OCR and TTS
 * 
 * @param {File} file - Image file to process
 * @param {Function} onProgress - Progress callback (0-100)
 * @returns {Promise} Processing result
 */
export const processImage = async (file, onProgress) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/process-image', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    onUploadProgress: (progressEvent) => {
      if (onProgress) {
        const percentCompleted = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        );
        onProgress(percentCompleted);
      }
    },
  });
  
  return response.data;
};

/**
 * Process a PDF file with OCR/extraction and TTS
 * 
 * @param {File} file - PDF file to process
 * @param {Function} onProgress - Progress callback (0-100)
 * @returns {Promise} Processing result
 */
export const processPdf = async (file, onProgress) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/process-pdf', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    onUploadProgress: (progressEvent) => {
      if (onProgress) {
        const percentCompleted = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        );
        onProgress(percentCompleted);
      }
    },
  });
  
  return response.data;
};

/**
 * Check API health
 * 
 * @returns {Promise} Health status
 */
export const checkHealth = async () => {
  const response = await api.get('/health');
  return response.data;
};

/**
 * Determine file type and process accordingly
 * 
 * @param {File} file - File to process
 * @param {Function} onProgress - Progress callback
 * @returns {Promise} Processing result
 */
export const processFile = async (file, onProgress) => {
  const isPdf = file.type === 'application/pdf';
  
  if (isPdf) {
    return processPdf(file, onProgress);
  } else {
    return processImage(file, onProgress);
  }
};

/**
 * Get full URL for audio file
 * 
 * @param {string} audioPath - Relative audio path from API response
 * @returns {string} Full audio URL
 */
export const getAudioUrl = (audioPath) => {
  // If audioPath starts with http, it's already a full URL
  if (audioPath.startsWith('http')) {
    return audioPath;
  }
  
  // Otherwise, construct full URL
  return `${window.location.origin}${audioPath}`;
};

export default api;
