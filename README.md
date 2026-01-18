# বঙ্গশ্রুতি (BongoSruti)

**Bengali OCR and Text-to-Speech Application for Blind Users**

An accessible application that converts Bengali text from images and PDFs to speech, designed specifically for visually impaired users with full keyboard navigation and voice announcements.

## Features

- 📄 **PDF Processing**: Automatically detects scanned vs. text-based PDFs
- 🖼️ **Image OCR**: Extracts Bengali text from images (PNG, JPEG, TIFF, BMP)
- 🔊 **Text-to-Speech**: Converts extracted Bengali text to natural speech
- ⌨️ **Full Keyboard Control**: Every action accessible via keyboard
- 🗣️ **Voice Announcements**: Bengali voice feedback for all interactions
- 📍 **Word/Sentence Navigation**: Jump to specific words or sentences
- ⏩ **Speed Control**: Adjustable playback speed (0.5x to 2x)

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Space` | Play / Pause |
| `.` (period) | Next word |
| `,` (comma) | Previous word |
| `→` (Right Arrow) | Next sentence |
| `←` (Left Arrow) | Previous sentence |
| `+` | Increase speed |
| `-` | Decrease speed |
| `H` | Help (announce shortcuts) |
| `Escape` | Return to upload |

## Quick Start

### Prerequisites

```bash
# Install system dependencies (macOS)
brew install tesseract tesseract-lang poppler

# Verify Bengali language support
tesseract --list-langs | grep ben
```

### Running the Application

```bash
# Make the dev script executable
chmod +x dev.sh

# Run both backend and frontend
./dev.sh
```

This will:
1. Create a Python virtual environment (`env/`)
2. Install backend dependencies
3. Install frontend dependencies
4. Start both servers with logs saved to `logs/`

Access the application at: **http://localhost:3000**

## Manual Setup

### Backend

```bash
# Create virtual environment
python3 -m venv env
source env/bin/activate

# Install dependencies
cd backend
pip install -r requirements.txt

# Run server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm start
```

## Project Structure

```
bengali_tts_ocr_app_bongosruti/
├── dev.sh                    # Development script
├── logs/                     # Application logs
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI entry
│   │   ├── logging_config.py # Logging setup
│   │   ├── services/         # OCR, TTS, PDF processing
│   │   └── routers/          # API endpoints
│   └── requirements.txt
└── frontend/
    └── src/
        ├── App.js            # Main application
        ├── components/       # React components
        ├── hooks/            # Custom hooks
        └── utils/            # API client
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/process-image` | POST | OCR image → TTS |
| `/api/process-pdf` | POST | Process PDF → TTS |

## Technology Stack

- **Backend**: FastAPI, Python 3.10+
- **OCR**: Tesseract with Bengali language pack
- **TTS**: gTTS (Google Text-to-Speech)
- **PDF**: PyMuPDF, pdf2image
- **Frontend**: React 18
- **Accessibility**: ARIA, Web Speech API

## Accessibility Features

- Full keyboard navigation
- Voice announcements in Bengali
- High contrast dark theme
- Large text (minimum 18px)
- Clear focus indicators
- ARIA live regions for screen readers
- Semantic HTML structure
- Skip links

## License

MIT License
