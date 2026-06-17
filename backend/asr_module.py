"""
Automatic Speech Recognition (ASR) Module
Converts audio files to text using speech recognition and Whisper
"""
import os
import re
import logging
import subprocess
import concurrent.futures
import speech_recognition as sr
import librosa
import soundfile as sf
import torch
from pathlib import Path

try:
    from faster_whisper import WhisperModel
except ImportError:
    WhisperModel = None

logger = logging.getLogger(__name__)

VIDEO_FORMATS = {'.mp4', '.mov', '.avi', '.mkv', '.webm'}


class ASRProcessor:
    """Handle automatic speech recognition for audio files"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.whisper_model = None
        self.whisper_available = WhisperModel is not None
        self.whisper_model_name = os.getenv('ASR_MODEL_NAME', 'small.en')
        self.whisper_device = 'cuda' if torch.cuda.is_available() else 'cpu'
        logger.info("ASR Processor initialized")
        logger.info(f"Whisper available: {self.whisper_available}")
        if self.whisper_available:
            logger.info(f"Whisper model configured: {self.whisper_model_name} ({self.whisper_device})")
    
    def load_audio(self, audio_path, sr_rate=16000):
        """
        Load audio file and resample if needed
        
        Args:
            audio_path (str): Path to audio file
            sr_rate (int): Sample rate for resampling
            
        Returns:
            tuple: (audio_data, sample_rate)
        """
        temp_wav = None
        try:
            logger.info(f"Loading audio from: {audio_path}")
            ext = Path(audio_path).suffix.lower()
            if ext in VIDEO_FORMATS:
                temp_wav = self._extract_audio_from_video(audio_path, sr_rate)
                audio_path = temp_wav

            audio_data, sr_original = librosa.load(audio_path, sr=sr_rate)
            logger.info(f"Audio loaded successfully. Duration: {len(audio_data)/sr_rate:.2f}s")
            return audio_data, sr_rate
        except Exception as e:
            logger.error(f"Error loading audio: {str(e)}")
            raise
        finally:
            if temp_wav and os.path.exists(temp_wav):
                try:
                    os.remove(temp_wav)
                except OSError:
                    logger.warning(f"Unable to remove temporary audio file: {temp_wav}")

    def _extract_audio_from_video(self, video_path, sr_rate=16000):
        """
        Extract audio from a video file using ffmpeg
        """
        wav_path = str(Path(video_path).with_suffix('_extracted.wav'))
        logger.info(f"Extracting audio from video: {video_path} -> {wav_path}")
        try:
            result = subprocess.run(
                [
                    'ffmpeg',
                    '-y',
                    '-i', video_path,
                    '-ar', str(sr_rate),
                    '-ac', '1',
                    '-vn',
                    wav_path
                ],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            logger.info("Audio extraction successful")
            return wav_path
        except FileNotFoundError:
            logger.error("FFmpeg is not installed or not found in PATH.")
            raise Exception('FFmpeg is required to process MP4/video files. Install FFmpeg and restart the app.')
        except subprocess.CalledProcessError as e:
            stderr = e.stderr.decode(errors='ignore') if e.stderr else str(e)
            logger.error(f"FFmpeg extraction failed: {stderr}")
            raise Exception(f'Audio extraction from video failed: {stderr}')

    def _load_whisper_model(self):
        if self.whisper_model is not None:
            return

        if not self.whisper_available:
            raise ImportError('faster-whisper is not installed')

        try:
            logger.info(f"Loading Whisper model: {self.whisper_model_name}")
            self.whisper_model = WhisperModel(
                self.whisper_model_name,
                device=self.whisper_device,
                compute_type='int8' if self.whisper_device == 'cuda' else 'int8'
            )
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading Whisper model: {e}")
            raise

    def _transcribe_with_whisper(self, audio_path, language='en'):
        self._load_whisper_model()
        logger.info(f"Transcribing with Whisper: {audio_path}")
        segments, info = self.whisper_model.transcribe(
            audio_path,
            beam_size=5,
            language=language.split('-')[0],
            vad_filter=True
        )
        transcription = ' '.join(segment.text.strip() for segment in segments if segment.text.strip())
        logger.info(f"Whisper transcription completed. Length: {len(transcription)} characters")
        return transcription

    def clean_transcript(self, text):
        """Clean transcript: filter slang, informal words, filler words, and deduplicate repeated words/phrases."""
        if not text:
            return ""
        
        # 1. Slang and informal word filtering
        informal_replacements = {
            r'\bpagal\b': '',
            r'\byaar\b': '',
            r'\bbakwas\b': '',
            r'\bbro\b': '',
            r'\bdude\b': ''
        }
        cleaned = text
        for pattern, repl in informal_replacements.items():
            cleaned = re.sub(pattern, repl, cleaned, flags=re.IGNORECASE)
            
        # 2. Filler words filtering ("um", "uh", "ok", "okay")
        filler_patterns = [
            r'\bum\b',
            r'\buh\b',
            r'\bok\b',
            r'\bokay\b',
            r'\boh\b',
            r'\buh-huh\b'
        ]
        for pattern in filler_patterns:
            cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)
            
        # Clean up punctuation and spaces left behind by stripped words before we deduplicate
        cleaned = re.sub(r',\s*,', ',', cleaned)
        cleaned = re.sub(r'\s+', ' ', cleaned)
        cleaned = re.sub(r'\s+([.,!?])', r'\1', cleaned)
        cleaned = re.sub(r',+', ',', cleaned)
        
        # 3. Deduplication of adjacent repeated words (allowing optional comma/punctuation in between)
        cleaned = re.sub(r'\b(\w+)\b\s*[.,]?\s*\b\1\b', r'\1', cleaned, flags=re.IGNORECASE)
        # Repeat to handle multiple consecutive duplicates (e.g. "the the the" -> "the")
        cleaned = re.sub(r'\b(\w+)\b\s*[.,]?\s*\b\1\b', r'\1', cleaned, flags=re.IGNORECASE)
        
        # 4. Deduplication of two-word repeated phrases
        cleaned = re.sub(r'\b(\w+\s+\w+)\b\s*[.,]?\s*\b\1\b', r'\1', cleaned, flags=re.IGNORECASE)
        
        # 5. Clean up any trailing/leftover punctuation artifacts
        cleaned = re.sub(r',\s*[.]', '.', cleaned)
        cleaned = re.sub(r',\s*[?]', '?', cleaned)
        cleaned = re.sub(r',\s*[!]', '!', cleaned)
        cleaned = re.sub(r'([.,!?])\1+', r'\1', cleaned)
        cleaned = re.sub(r'\s+', ' ', cleaned)
        # Remove empty commas at the beginning or before space
        cleaned = re.sub(r'^,\s*', '', cleaned)
        cleaned = re.sub(r'\s*,\s*$', '', cleaned)
        
        return cleaned.strip()

    def transcribe_audio(self, audio_path, language='en-US', engine='google'):
        """
        Transcribe audio file to text
        
        Args:
            audio_path (str): Path to audio file
            language (str): Language code (default: 'en-US')
            engine (str): ASR engine ('google' or 'whisper')
            
        Returns:
            str: Transcribed text
        """
        try:
            logger.info(f"Starting transcription for: {audio_path} using engine: {engine}")
            
            if engine == 'whisper' and self.whisper_available:
                try:
                    text = self._transcribe_with_whisper(audio_path, language)
                    return self.clean_transcript(text)
                except Exception as whisper_error:
                    logger.warning(f"Whisper transcription failed: {whisper_error}. Falling back to Google ASR.")
 
            # Get duration and check if we should go straight to chunking
            duration = self.get_audio_duration(audio_path)
            
            # Load and convert to WAV for compatibility
            audio_data, sr_rate = self.load_audio(audio_path)
            wav_path = audio_path.replace(Path(audio_path).suffix, '_temp.wav')
            sf.write(wav_path, audio_data, sr_rate, subtype='PCM_16')
            
            if duration > 30:
                logger.info(f"Audio duration {duration:.2f}s is longer than 30s. Routing directly to parallel chunk transcription.")
                text = self._transcribe_chunks(wav_path, language)
                if os.path.exists(wav_path):
                    os.remove(wav_path)
                return self.clean_transcript(text)
                
            with sr.AudioFile(wav_path) as source:
                audio = self.recognizer.record(source)
            
            try:
                text = self.recognizer.recognize_google(audio, language=language)
                logger.info(f"Transcription successful. Length: {len(text)} characters")
                
                if os.path.exists(wav_path):
                    os.remove(wav_path)
                
                return self.clean_transcript(text)
            except sr.UnknownValueError:
                logger.warning("Could not understand audio. Trying alternative method...")
                text = self._transcribe_chunks(wav_path, language)
                if os.path.exists(wav_path):
                    os.remove(wav_path)
                return self.clean_transcript(text)
            except sr.RequestError as e:
                logger.error(f"Speech Recognition API error: {str(e)}")
                raise Exception(f"Speech Recognition service error: {str(e)}")
        except Exception as e:
            logger.error(f"Transcription error: {str(e)}")
            raise
   
    def _transcribe_chunks(self, wav_path, language='en-US', chunk_duration=30):
        """
        Transcribe audio in chunks for better accuracy on long files in parallel
        
        Args:
            wav_path (str): Path to WAV file
            language (str): Language code
            chunk_duration (int): Duration of each chunk in seconds
            
        Returns:
            str: Complete transcription
        """
        try:
            logger.info(f"Transcribing in chunks of {chunk_duration}s in parallel...")
            
            audio_data, sr_rate = librosa.load(wav_path, sr=16000)
            chunk_samples = chunk_duration * sr_rate
            
            chunks_info = []
            for i in range(0, len(audio_data), chunk_samples):
                chunk = audio_data[i:i + chunk_samples]
                chunk_index = i // chunk_samples
                chunk_wav = wav_path.replace('.wav', f'_chunk_{chunk_index}.wav')
                sf.write(chunk_wav, chunk, sr_rate, subtype='PCM_16')
                chunks_info.append((chunk_index, chunk_wav))
            
            def transcribe_single_chunk(index, chunk_path):
                local_recognizer = sr.Recognizer()
                try:
                    with sr.AudioFile(chunk_path) as source:
                        audio = local_recognizer.record(source)
                    text = local_recognizer.recognize_google(audio, language=language)
                    logger.info(f"Chunk {index + 1} transcribed successfully")
                    return index, text
                except sr.UnknownValueError:
                    logger.warning(f"Google ASR could not understand chunk {index + 1}")
                    return index, ""
                except Exception as e:
                    logger.warning(f"Error transcribing chunk {index + 1}: {str(e)}")
                    return index, ""
                finally:
                    if os.path.exists(chunk_path):
                        try:
                            os.remove(chunk_path)
                        except OSError as e:
                            logger.warning(f"Failed to remove chunk file {chunk_path}: {e}")

            results = {}
            # Limit concurrent requests to 8 workers to prevent API rate limiting
            max_workers = min(8, len(chunks_info))
            
            if max_workers > 0:
                with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                    future_to_chunk = {
                        executor.submit(transcribe_single_chunk, idx, path): idx
                        for idx, path in chunks_info
                    }
                    for future in concurrent.futures.as_completed(future_to_chunk):
                        idx, text = future.result()
                        results[idx] = text
            
            # Reconstruct the full text in original chronological order
            ordered_texts = [results.get(idx, "") for idx in range(len(chunks_info))]
            full_text = ' '.join(t.strip() for t in ordered_texts if t.strip())
            return full_text
            
        except Exception as e:
            logger.error(f"Parallel chunk transcription error: {str(e)}")
            # Cleanup any remaining chunk files if exception occurs
            for idx, path in chunks_info:
                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except OSError:
                        pass
            raise

    def get_audio_duration(self, audio_path):
        """
        Get duration of audio file in seconds
        
        Args:
            audio_path (str): Path to audio file
            
        Returns:
            float: Duration in seconds
        """
        try:
            audio_data, sr_rate = librosa.load(audio_path, sr=16000)
            duration = len(audio_data) / sr_rate
            return duration
        except Exception as e:
            logger.error(f"Error getting audio duration: {str(e)}")
            return 0


# Create singleton instance
asr_processor = ASRProcessor()


def transcribe(audio_path, language='en-US', engine='google'):
    """Convenience function for transcription"""
    return asr_processor.transcribe_audio(audio_path, language, engine)


def get_duration(audio_path):
    """Convenience function to get audio duration"""
    return asr_processor.get_audio_duration(audio_path)
