"""
Configuration settings for the Lecture Notes Generator
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Flask Configuration
FLASK_ENV = os.getenv('FLASK_ENV', 'development')
FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True') == 'True'
FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))

# Audio Configuration
AUDIO_UPLOAD_FOLDER = os.getenv('AUDIO_UPLOAD_FOLDER', './uploads')
MAX_AUDIO_SIZE = int(os.getenv('MAX_AUDIO_SIZE', 52428800))  # 50MB
ALLOWED_AUDIO_FORMATS = set(os.getenv('ALLOWED_AUDIO_FORMATS', 'wav,mp3,ogg,m4a,mp4').split(','))

# Summarization Configuration
SUMMARY_MIN_LENGTH = int(os.getenv('SUMMARY_MIN_LENGTH', 50))
SUMMARY_MAX_LENGTH = int(os.getenv('SUMMARY_MAX_LENGTH', 150))
BART_MODEL_NAME = os.getenv('BART_MODEL_NAME', 'facebook/bart-large-cnn')

# PDF Configuration
PDF_TITLE = os.getenv('PDF_TITLE', 'Lecture Notes')
PDF_AUTHOR = os.getenv('PDF_AUTHOR', 'AI Lecture Generator')
PDF_INCLUDE_TIMESTAMP = os.getenv('PDF_INCLUDE_TIMESTAMP', 'True') == 'True'

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# Create upload folder if it doesn't exist
if not os.path.exists(AUDIO_UPLOAD_FOLDER):
    os.makedirs(AUDIO_UPLOAD_FOLDER)
