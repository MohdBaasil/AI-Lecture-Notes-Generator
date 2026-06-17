# AI Lecture Notes Generator

Transform lectures into concise, structured notes automatically using Artificial Intelligence.

## Overview

This application combines **Automatic Speech Recognition (ASR)** and **BART (Bidirectional Auto-Regressive Transformers)** to:
- Convert audio lectures to text
- Summarize transcriptions intelligently
- Generate downloadable PDF notes

## Features

✨ **Core Functionality**
- 🎙️ Record lectures or upload audio files (WAV, MP3, OGG)
- 📝 Real-time speech-to-text transcription
- 🤖 AI-powered abstractive summarization with BART
- 📄 Export notes as formatted PDF
- 💾 Download locally for archival

✨ **Quality Features**
- Support for multiple audio formats
- Adjustable summarization length
- Professional PDF formatting with metadata
- User-friendly web interface

## Requirements

- Python 3.8 or higher
- pip package manager
- ~2GB disk space for models (auto-downloaded on first run)

### System Dependencies (Optional)
- FFmpeg (for advanced audio processing)
  - Windows: `choco install ffmpeg` or download from ffmpeg.org
  - Linux: `sudo apt-get install ffmpeg`
  - macOS: `brew install ffmpeg`

## Installation

### 1. Clone/Setup Project
```bash
cd "d:\AI Lecture Notes Generator"
```

### 2. Create Virtual Environment (Recommended)
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Linux/macOS
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
# Copy and edit .env.example to .env
cp .env.example .env
```

## Usage

### Start the Application
```bash
python backend/app.py
```

Then open your browser to: **http://localhost:5000**

### Workflow
1. **Upload/Record**: Select an audio file or record directly
2. **Transcribe**: Click "Transcribe" to convert speech to text
3. **Summarize**: Review transcription and generate summary
4. **Download**: Export final notes as PDF

## Project Structure

```
AI Lecture Notes Generator/
├── backend/
│   ├── app.py              # Flask server
│   ├── asr_module.py       # Speech recognition
│   ├── summarizer.py       # BART summarization
│   ├── pdf_generator.py    # PDF creation
│   └── config.py           # Settings
├── frontend/
│   ├── index.html          # UI markup
│   ├── style.css           # Styling
│   └── script.js           # Interactions
├── models/                 # Model cache directory
├── requirements.txt        # Dependencies
└── README.md              # This file
```

## API Endpoints

### `/api/transcribe` (POST)
Converts audio to text
- **Input**: Audio or video file (WAV, MP3, OGG, M4A, MP4)
- **Output**: JSON with transcription

### `/api/summarize` (POST)
Generates summary from text
- **Input**: Text, summary length (optional)
- **Output**: JSON with summary

### `/api/export-pdf` (POST)
Creates downloadable PDF
- **Input**: Transcription and summary
- **Output**: PDF file

## Model Information

### ASR (Automatic Speech Recognition)
- **Library**: speech_recognition + librosa
- **Supports**: Multiple audio formats and languages
- **Accuracy**: Depends on audio quality and background noise

### Summarization (BART)
- **Model**: facebook/bart-large-cnn
- **Type**: Abstractive summarization
- **Advantage**: Creates new sentences, not just extracts
- **Download Size**: ~1.2GB on first run

## Troubleshooting

### Models Not Downloading
```bash
# Manually download with pip
pip install --upgrade transformers
```

### Audio Issues
- Ensure microphone is connected and permissions granted
- Try different audio formats (WAV > MP3 > OGG)
- Install FFmpeg for better compatibility and to support MP4/video uploads

### Memory Issues
- Reduce summary length parameter
- Close other applications
- Increase system RAM or use GPU

### Flask Port Already in Use
```bash
# Change port in backend/config.py
# Or kill process on port 5000
```

## Performance Tips

1. **GPU Acceleration** (Optional)
   - Install CUDA and torch GPU version for faster processing
   - Summarization 5-10x faster on GPU

2. **Model Caching**
   - First run downloads ~1.5GB of models
   - Subsequent runs are instant

3. **Audio Quality**
   - Use high-quality microphone or clean recordings
   - Minimal background noise improves accuracy

## Future Enhancements

- [ ] Multi-language support
- [ ] Batch processing multiple files
- [ ] Custom summarization models
- [ ] Cloud storage integration
- [ ] Mobile app version
- [ ] Real-time collaboration
- [ ] Advanced formatting options

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create feature branch: `git checkout -b feature/YourFeature`
3. Commit changes: `git commit -m 'Add YourFeature'`
4. Push to branch: `git push origin feature/YourFeature`
5. Open a Pull Request

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:
- Check FAQ in documentation
- Open GitHub Issues
- Review existing solutions

## Acknowledgments

- BART Model: Meta/Facebook Research
- Speech Recognition: SpeechRecognition library
- Flask: Flask web framework team

---

**Made with ❤️ for better learning and note-taking**
