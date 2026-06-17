"""
Text Summarization Module
Uses BART model for abstractive summarization of transcribed text
"""
import logging
import re
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

logger = logging.getLogger(__name__)

STOPWORDS = {
    'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an', 'and', 'any', 'are', 'aren', 'as', 'at',
    'be', 'because', 'been', 'before', 'being', 'below', 'between', 'both', 'but', 'by', 'can', 'could', 'did', 'do',
    'does', 'doing', 'down', 'during', 'each', 'few', 'for', 'from', 'further', 'had', 'has', 'have', 'having', 'he',
    'her', 'here', 'hers', 'him', 'himself', 'his', 'how', 'i', 'if', 'in', 'into', 'is', 'it', 'its', 'itself', 'just',
    'me', 'more', 'most', 'my', 'myself', 'no', 'nor', 'not', 'of', 'off', 'on', 'once', 'only', 'or', 'other', 'our',
    'ours', 'ourselves', 'out', 'over', 'own', 's', 'same', 'she', 'should', 'so', 'some', 'such', 'than', 'that', 'the',
    'their', 'theirs', 'them', 'themselves', 'then', 'there', 'these', 'they', 'this', 'those', 'through', 'to', 'too',
    'under', 'until', 'up', 'very', 'was', 'we', 'were', 'what', 'when', 'where', 'which', 'while', 'who', 'whom',
    'why', 'with', 'would', 'you', 'your', 'yours', 'yourself', 'yourselves'
}

BAD_SUMMARY_PATTERNS = [
    r'\bibn\b',
    r'\bbackup\b',
    r'\bplay checkers\b',
    r'\btwo classification\b',
    r'\bproduction about\b',
    r'\bprotected models\b',
    r'\bacquire and clean up data\b'
]

SENTENCE_SPLIT_PATTERN = re.compile(r'(?<=[.!?])\s+')


class TextSummarizer:
    """Handle text summarization using BART model"""

    def __init__(self, model_name='facebook/bart-large-cnn'):
        """
        Initialize the summarizer with BART model

        Args:
            model_name (str): HuggingFace model identifier
        """
        try:
            logger.info(f"Loading BART model: {model_name}")

            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
            if self.device.type == 'cuda':
                logger.info("GPU detected. Using GPU acceleration.")
            else:
                logger.info("GPU not available. Using CPU.")

            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
            self.model.to(self.device)

            generation_config = getattr(self.model, 'generation_config', None)
            if generation_config is not None and getattr(generation_config, 'forced_bos_token_id', None) is None:
                generation_config.forced_bos_token_id = self.model.config.bos_token_id

            logger.info("BART model loaded successfully")

        except Exception as e:
            logger.error(f"Error loading BART model: {str(e)}")
            raise

    def _split_into_segments(self, text, target_words=600):
        """Split text into segments of approximately target_words, ending on sentence boundaries."""
        sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]
        if not sentences:
            # Fallback: split by word count
            words = text.split()
            segments = []
            for i in range(0, len(words), target_words):
                segments.append(" ".join(words[i:i+target_words]))
            return segments

        segments = []
        current_segment_sentences = []
        current_word_count = 0

        for sentence in sentences:
            words_in_sentence = len(sentence.split())
            if current_word_count + words_in_sentence > target_words and current_segment_sentences:
                segments.append(" ".join(current_segment_sentences))
                current_segment_sentences = [sentence]
                current_word_count = words_in_sentence
            else:
                current_segment_sentences.append(sentence)
                current_word_count += words_in_sentence

        if current_segment_sentences:
            segments.append(" ".join(current_segment_sentences))

        return segments

    def summarize(self, text, min_length=50, max_length=150):
        """
        Summarize text using a segment-based approach:
        1. Split the text into segments of ~600 words.
        2. For each segment, extract 2-3 key technical points using BART.
        3. Compile all points directly into a detailed list of bullet points.
        """
        try:
            if not text or len(text.strip()) == 0:
                logger.warning("Empty text provided for summarization")
                return ""

            logger.info(f"Summarizing text. Original length: {len(text)} chars")

            if len(text) < 100:
                logger.warning("Text too short for effective summarization")
                return text

            # 1. Split into segments
            segments = self._split_into_segments(text, target_words=600)
            logger.info(f"Split text into {len(segments)} segments for processing.")

            compiled_bullets = []
            
            # 2. Extract takeaways from each segment
            for idx, segment in enumerate(segments):
                logger.info(f"Processing segment {idx + 1}/{len(segments)} ({len(segment.split())} words)")
                
                num_words = len(segment.split())
                if num_words < 150:
                    num_points = 1
                elif num_words < 350:
                    num_points = 2
                else:
                    num_points = 3
                
                points = self.extract_key_points(segment, num_points=num_points)
                for point in points:
                    point_cleaned = point.strip()
                    if point_cleaned:
                        if not point_cleaned.endswith(('.', '!', '?')):
                            point_cleaned += '.'
                        # Capitalize first letter
                        point_cleaned = point_cleaned[0].upper() + point_cleaned[1:]
                        compiled_bullets.append(f"- {point_cleaned}")

            if not compiled_bullets:
                logger.warning("No bullets generated. Falling back to simple summary.")
                return self._extractive_summary(text, num_sentences=3)

            summary_result = "\n".join(compiled_bullets)
            logger.info(f"Detailed bullet compilation generated. Number of bullets: {len(compiled_bullets)}")
            return summary_result

        except Exception as e:
            logger.error(f"Summarization error: {str(e)}")
            raise

    def extract_key_points(self, text, num_points=5):
        """
        Extract key points from text using abstractive summarization

        Args:
            text (str): Text to extract from
            num_points (int): Number of key points

        Returns:
            list: Key points as sentences
        """
        try:
            logger.info(f"Extracting {num_points} key points from text")

            inputs = self.tokenizer(
                text,
                return_tensors='pt',
                truncation=True,
                max_length=1024,
                padding='longest'
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            outputs = self.model.generate(
                **inputs,
                min_length=20,
                max_length=30 * num_points,
                num_beams=8,
                length_penalty=2.0,
                no_repeat_ngram_size=3,
                early_stopping=True
            )

            summary_text = self.tokenizer.decode(
                outputs[0],
                skip_special_tokens=True,
                clean_up_tokenization_spaces=True
            )
            sentences = summary_text.replace('\n', ' ').split('. ')
            key_points = [sentence.strip() for sentence in sentences if sentence.strip()][:num_points]

            logger.info(f"Extracted {len(key_points)} key points")

            return key_points

        except Exception as e:
            logger.error(f"Key point extraction error: {str(e)}")
            raise

    def _score_sentence(self, sentence, freq):
        words = re.findall(r"\w+", sentence.lower())
        if not words:
            return 0.0
        return sum(freq.get(word, 0.0) for word in words) / len(words)

    def _extractive_summary(self, text, num_sentences=3):
        sentences = [s.strip() for s in SENTENCE_SPLIT_PATTERN.split(text) if s.strip()]
        if len(sentences) <= num_sentences:
            return ' '.join(sentences)

        words = re.findall(r"\w+", text.lower())
        freq = {}
        for word in words:
            if word in STOPWORDS:
                continue
            freq[word] = freq.get(word, 0) + 1
        if not freq:
            return ' '.join(sentences[:num_sentences])

        max_freq = max(freq.values())
        for word in freq:
            freq[word] /= max_freq

        ranked = sorted(
            ((self._score_sentence(sentence, freq), sentence) for sentence in sentences),
            key=lambda x: x[0],
            reverse=True
        )
        summary_sentences = [sentence for _, sentence in ranked[:num_sentences]]
        return ' '.join(summary_sentences)

    def _is_unreliable_summary(self, summary):
        summary_lower = summary.lower()
        if len(summary_lower) < 50:
            return True
        for pattern in BAD_SUMMARY_PATTERNS:
            if re.search(pattern, summary_lower):
                return True
        return False

    def get_model_info(self):
        """Get information about the current model"""
        return {
            'model': self.model.config.model_type,
            'model_name': self.model.config.architectures[0] if self.model.config.architectures else 'Unknown',
            'parameters': sum(p.numel() for p in self.model.parameters()),
            'gpu_available': torch.cuda.is_available(),
            'device': 'GPU' if torch.cuda.is_available() else 'CPU'
        }


# Create singleton instance
summarizer = TextSummarizer()


def summarize_text(text, min_length=50, max_length=150):
    """Convenience function for text summarization"""
    return summarizer.summarize(text, min_length, max_length)


def get_key_points(text, num_points=5):
    """Convenience function to extract key points"""
    return summarizer.extract_key_points(text, num_points)


def get_summarizer_info():
    """Get summarizer information"""
    return summarizer.get_model_info()
