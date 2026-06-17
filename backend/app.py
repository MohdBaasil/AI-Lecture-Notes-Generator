"""
Main Flask Application for Lecture Notes Generator
Handles API endpoints for transcription, summarization, and PDF generation
"""
import os
import logging
import uuid
import yt_dlp
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import config
from asr_module import transcribe, get_duration
from summarizer import summarize_text, get_key_points
from pdf_generator import generate_full_notes, generate_summary_only
from chat_engine import answer_question
from study_generator import generate_study_materials
from topic_extractor import extract_topics

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, 
           template_folder='../frontend',
           static_folder='../frontend',
           static_url_path='')

app.config['UPLOAD_FOLDER'] = config.AUDIO_UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = config.MAX_AUDIO_SIZE

logger.info("Lecture Notes Generator API Started")


# Routes
@app.route('/')
def index():
    """Serve main HTML page"""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'version': '1.0.0'})


@app.route('/api/transcribe', methods=['POST'])
def api_transcribe():
    """
    API endpoint for transcription
    Expects audio file in request.files
    """
    try:
        logger.info("Transcription request received")
        
        # Check if file is present
        if 'audio' not in request.files:
            logger.warning("No audio file in request")
            return jsonify({'error': 'No audio file provided'}), 400
        
        file = request.files['audio']
        
        if file.filename == '':
            logger.warning("Empty filename")
            return jsonify({'error': 'No selected file'}), 400
        
        # Check file extension
        file_ext = os.path.splitext(file.filename)[1].lower().strip('.')
        if file_ext not in config.ALLOWED_AUDIO_FORMATS:
            logger.warning(f"Invalid file format: {file_ext}")
            return jsonify({'error': f'Invalid format. Allowed: {", ".join(config.ALLOWED_AUDIO_FORMATS)}'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        audio_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(audio_path)
        logger.info(f"Audio file saved: {audio_path}")
        
        # Get audio duration
        duration = get_duration(audio_path)
        logger.info(f"Audio duration: {duration:.2f}s")
        
        # Get language and engine parameters
        language = request.form.get('language', 'en-US')
        if language == 'auto':
            language = 'en-US'
        engine = request.form.get('engine', 'google')
            
        # Transcribe
        logger.info(f"Starting transcription process (lang: {language}, engine: {engine})...")
        text = transcribe(audio_path, language=language, engine=engine)
        
        logger.info("Transcription completed successfully")
        
        return jsonify({
            'success': True,
            'transcription': text,
            'duration': round(duration, 2),
            'character_count': len(text)
        })
    
    except Exception as e:
        logger.error(f"Transcription error: {str(e)}")
        return jsonify({'error': f'Transcription failed: {str(e)}'}), 500


@app.route('/api/transcribe-url', methods=['POST'])
def api_transcribe_url():
    """
    API endpoint for transcribing from a YouTube/online video URL.
    Downloads the audio stream using yt-dlp, transcribes it, and cleans up.
    """
    temp_wav = None
    try:
        logger.info("URL Transcription request received")
        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({'error': 'No URL provided'}), 400
            
        url = data['url']
        language = data.get('language', 'en-US')
        if language == 'auto':
            language = 'en-US'
        engine = data.get('engine', 'google')
        
        if not url or len(url.strip()) == 0:
            return jsonify({'error': 'Empty URL provided'}), 400
            
        logger.info(f"Downloading from URL: {url} (lang: {language}, engine: {engine})")
        
        # Create a unique filename template in the uploads directory
        unique_id = str(uuid.uuid4())
        output_template = os.path.join(app.config['UPLOAD_FOLDER'], f"yt_{unique_id}")
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'wav',
                'preferredquality': '192',
            }],
            'outtmpl': output_template,
            'quiet': True,
            'no_warnings': True,
        }
        
        # Download audio
        video_title = "YouTube Lecture"
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            video_title = info.get('title', 'YouTube Video')
            
        # The postprocessor extracts the file as WAV and appends .wav to the template
        temp_wav = f"{output_template}.wav"
        
        # Fallback check to find the file if output template behaves slightly differently
        if not os.path.exists(temp_wav):
            matches = [
                os.path.join(app.config['UPLOAD_FOLDER'], f) 
                for f in os.listdir(app.config['UPLOAD_FOLDER']) 
                if f.startswith(f"yt_{unique_id}") and f.endswith(".wav")
            ]
            if matches:
                temp_wav = matches[0]
            else:
                return jsonify({'error': 'Failed to locate downloaded audio file on server'}), 500
                
        logger.info(f"Audio downloaded. Title: {video_title}, Path: {temp_wav}")
        
        # Get audio duration
        duration = get_duration(temp_wav)
        logger.info(f"Audio duration: {duration:.2f}s")
        
        # Transcribe
        logger.info(f"Starting ASR process for URL audio...")
        text = transcribe(temp_wav, language=language, engine=engine)
        
        logger.info("URL Transcription completed successfully")
        
        # Clean up
        if os.path.exists(temp_wav):
            os.remove(temp_wav)
            temp_wav = None
            
        return jsonify({
            'success': True,
            'transcription': text,
            'duration': round(duration, 2),
            'character_count': len(text),
            'title': video_title
        })
        
    except Exception as e:
        logger.error(f"URL Transcription error: {str(e)}")
        # Cleanup on failure
        if temp_wav and os.path.exists(temp_wav):
            try:
                os.remove(temp_wav)
            except OSError:
                pass
        return jsonify({'error': f'URL Transcription failed: {str(e)}'}), 500


@app.route('/api/summarize', methods=['POST'])
def api_summarize():
    """
    API endpoint for text summarization
    Expects JSON with 'text', optional 'min_length', 'max_length'
    """
    try:
        logger.info("Summarization request received")
        
        data = request.get_json()
        
        if not data or 'text' not in data:
            logger.warning("No text provided for summarization")
            return jsonify({'error': 'No text provided'}), 400
        
        text = data['text']
        min_length = data.get('min_length', config.SUMMARY_MIN_LENGTH)
        max_length = data.get('max_length', config.SUMMARY_MAX_LENGTH)
        
        if not text or len(text.strip()) == 0:
            return jsonify({'error': 'Empty text provided'}), 400
        
        logger.info(f"Summarizing text. Input length: {len(text)}")
        
        # Generate summary
        summary = summarize_text(text, min_length, max_length)
        
        logger.info(f"Summary generated. Output length: {len(summary)}")
        
        return jsonify({
            'success': True,
            'summary': summary,
            'original_length': len(text),
            'summary_length': len(summary),
            'compression_ratio': round(len(summary) / len(text), 2)
        })
    
    except Exception as e:
        logger.error(f"Summarization error: {str(e)}")
        return jsonify({'error': f'Summarization failed: {str(e)}'}), 500


@app.route('/api/extract-keypoints', methods=['POST'])
def api_extract_keypoints():
    """
    API endpoint to extract key points from text
    Expects JSON with 'text', optional 'num_points'
    """
    try:
        logger.info("Key point extraction request received")
        
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'No text provided'}), 400
        
        text = data['text']
        num_points = data.get('num_points', 5)
        
        if not text or len(text.strip()) == 0:
            return jsonify({'error': 'Empty text provided'}), 400
        
        logger.info(f"Extracting {num_points} key points")
        
        # Extract key points
        key_points = get_key_points(text, num_points)
        
        logger.info(f"Extracted {len(key_points)} key points")
        
        return jsonify({
            'success': True,
            'key_points': key_points
        })
    
    except Exception as e:
        logger.error(f"Key point extraction error: {str(e)}")
        return jsonify({'error': f'Key point extraction failed: {str(e)}'}), 500


@app.route('/api/export-pdf', methods=['POST'])
def api_export_pdf():
    """
    API endpoint to export notes as PDF
    Expects JSON with 'title', 'transcription', 'summary'
    """
    try:
        logger.info("PDF export request received")
        
        data = request.get_json()
        
        required_fields = ['title', 'transcription']
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields: title, transcription'}), 400
        
        title = data['title']
        transcription = data['transcription']
        summary = data.get('summary', '')
        export_type = data.get('type', 'full')  # 'full' or 'summary'
        
        if export_type == 'summary' and (not summary or len(summary.strip()) == 0):
            return jsonify({'error': 'Cannot export summary only when summary is empty'}), 400
        
        logger.info(f"Generating {export_type} PDF: {title}")
        
        # Generate PDF
        if export_type == 'full':
            pdf_path = generate_full_notes(title, transcription, summary)
        else:
            pdf_path = generate_summary_only(title, summary)
        
        logger.info(f"PDF generated at: {pdf_path}")
        
        # Send file
        return send_file(
            pdf_path,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=os.path.basename(pdf_path)
        )
    
    except Exception as e:
        logger.error(f"PDF export error: {str(e)}")
        return jsonify({'error': f'PDF export failed: {str(e)}'}), 500


@app.route('/api/chat', methods=['POST'])
def api_chat():
    """
    API endpoint for Q&A chatbot
    Expects JSON with 'question' and 'transcription'
    """
    try:
        data = request.get_json()
        if not data or 'question' not in data or 'transcription' not in data:
            logger.warning("Chat request missing required fields")
            return jsonify({'error': 'Missing required fields: question, transcription'}), 400
            
        question = data['question']
        transcription = data['transcription']
        logger.info(f"Chat request received: question='{question}', transcription_len={len(transcription)}")
        
        answer = answer_question(question, transcription)
        
        return jsonify({
            'success': True,
            'answer': answer
        })
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        return jsonify({'error': f'Chat failed: {str(e)}'}), 500


@app.route('/api/generate-study-material', methods=['POST'])
def api_generate_study_material():
    """
    API endpoint to generate flashcards and quizzes
    Expects JSON with 'transcription'
    """
    try:
        logger.info("Study materials generation request received")
        data = request.get_json()
        
        if not data or 'transcription' not in data:
            return jsonify({'error': 'Missing required field: transcription'}), 400
            
        transcription = data['transcription']
        
        materials = generate_study_materials(transcription)
        
        return jsonify({
            'success': True,
            'flashcards': materials['flashcards'],
            'quiz': materials['quiz']
        })
    except Exception as e:
        logger.error(f"Study materials error: {str(e)}")
        return jsonify({'error': f'Study materials generation failed: {str(e)}'}), 500


@app.route('/api/concept-map', methods=['POST'])
def api_concept_map():
    """
    API endpoint to generate a hierarchical topic map
    Expects JSON with 'transcription' and optional 'title'
    """
    try:
        logger.info("Concept map extraction request received")
        data = request.get_json()
        
        if not data or 'transcription' not in data:
            return jsonify({'error': 'Missing required field: transcription'}), 400
            
        transcription = data['transcription']
        title = data.get('title', 'Lecture Overview')
        
        concept_map = extract_topics(transcription, title)
        
        return jsonify({
            'success': True,
            'concept_map': concept_map
        })
    except Exception as e:
        logger.error(f"Concept map error: {str(e)}")
        return jsonify({'error': f'Concept map extraction failed: {str(e)}'}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    logger.warning(f"404 error: {request.path}")
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"500 error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info(f"Starting Flask app on port {config.FLASK_PORT}")
    app.run(
        host='0.0.0.0',
        port=config.FLASK_PORT,
        debug=config.FLASK_DEBUG
    )
