<!-- Workspace-specific instructions for the Lecture Notes Generator project -->

## Project Overview
AI-powered Lecture Notes Generator that converts speech to text using ASR, summarizes content using BART, and exports notes as PDF.

## Key Technologies
- **Backend**: Flask
- **ASR Model**: Speech Recognition (librosa, soundfile, speech_recognition)
- **Summarization**: BART (transformers library)
- **PDF Export**: ReportLab or pypdf
- **Frontend**: HTML/CSS/JavaScript

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js (optional, for advanced frontend features)
- pip package manager

### Installation
1. Install Python dependencies: `pip install -r requirements.txt`
2. Download BART model files (automatic on first use)
3. Configure audio input device in `backend/config.py`

### Running the Application
1. Start backend: `python backend/app.py`
2. Open frontend: `http://localhost:5000`
3. Upload audio or record lecture
4. Get AI-generated summary
5. Download as PDF

## Project Structure
```
├── backend/
│   ├── app.py                 # Flask application
│   ├── asr_module.py         # Speech-to-text functionality
│   ├── summarizer.py         # BART summarization
│   ├── pdf_generator.py      # PDF export
│   └── config.py             # Configuration settings
├── frontend/
│   ├── index.html            # Main UI
│   ├── style.css             # Styling
│   └── script.js             # Frontend logic
├── models/                    # Pre-trained models cache
├── requirements.txt          # Python dependencies
├── README.md                 # Project documentation
└── .env.example              # Environment variables template
```

## Features
- Record or upload audio files
- Real-time speech-to-text transcription
- AI-powered text summarization
- PDF report generation
- Download notes locally

## Development Notes
- Models are cached locally to avoid repeated downloads
- Audio processing supports WAV, MP3, and OGG formats
- BART provides high-quality abstractive summarization
- PDF includes metadata and formatting options
