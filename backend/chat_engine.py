"""
Chat Engine Module
Handles Q&A chatbot using local context-aware retrieval (RAG) over the transcription
"""
import logging
import re
import numpy as np
from summarizer import summarize_text

logger = logging.getLogger(__name__)

# Stopwords for TF-IDF filter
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

def normalize_query_terms(text):
    """Normalize common abbreviations to their full forms for better TF-IDF matching"""
    text = text.lower()
    replacements = {
        r'\bml\b': 'machine learning',
        r'\bai\b': 'artificial intelligence',
        r'\bdl\b': 'deep learning',
        r'\bnn\b': 'neural network',
        r'\bnns\b': 'neural networks',
        r'\bnlp\b': 'natural language processing',
        r'\bcv\b': 'computer vision',
        r'\bllm\b': 'large language model',
        r'\bllms\b': 'large language models',
        r'\brag\b': 'retrieval augmented generation',
        r'\bgpt\b': 'generative pre-trained transformer'
    }
    for pattern, repl in replacements.items():
        text = re.sub(pattern, repl, text)
    return text

def clean_text(text):
    """Tokenize, normalize, and clean text into lowercased words"""
    normalized = normalize_query_terms(text)
    words = re.findall(r'\b\w+\b', normalized)
    return [w for w in words if w not in STOPWORDS]

def get_context_windows(transcript, window_size=3, step=2):
    """
    Split the transcript into overlapping sentence windows to serve as paragraphs
    """
    # Split into sentences
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', transcript) if s.strip()]
    
    # Fallback: if there are no punctuation marks and it's just one long block, split by word count
    if len(sentences) <= 1:
        words = transcript.split()
        if len(words) > 40:
            sentences = []
            segment_len = 15  # words per sentence fallback
            for i in range(0, len(words), segment_len):
                sentences.append(" ".join(words[i:i+segment_len]))
    
    if not sentences:
        return []
    
    windows = []
    for i in range(0, len(sentences), step):
        end = min(i + window_size, len(sentences))
        window_text = " ".join(sentences[i:end])
        windows.append(window_text)
        if end == len(sentences):
            break
    return windows

def retrieve_best_context(question, windows):
    """
    Calculate the similarity between the question and each context window using TF-IDF.
    Returns the most relevant window text.
    """
    if not windows:
        return ""
    
    # Tokenize question and windows
    q_words = clean_text(question)
    if not q_words:
        return windows[0]  # Fallback if question has only stopwords
    
    win_words = [clean_text(w) for w in windows]
    
    # Vocabulary
    vocab = set(q_words)
    for words in win_words:
        vocab.update(words)
    vocab = list(vocab)
    vocab_index = {word: i for i, word in enumerate(vocab)}
    
    # Compute Document Frequency (DF) for IDF calculation
    df = {}
    for word in vocab:
        count = sum(1 for w_list in win_words if word in w_list)
        df[word] = count if count > 0 else 1
    
    # Compute IDF
    num_docs = len(windows)
    idf = {word: np.log((1 + num_docs) / (1 + df[word])) + 1 for word in vocab}
    
    # Vectorize context windows
    win_vectors = []
    for words in win_words:
        vec = np.zeros(len(vocab))
        for w in words:
            if w in vocab_index:
                vec[vocab_index[w]] += 1
        # Apply TF-IDF weighting
        for w in set(words):
            if w in vocab_index:
                vec[vocab_index[w]] *= idf[w]
        win_vectors.append(vec)
        
    # Vectorize question
    q_vec = np.zeros(len(vocab))
    for w in q_words:
        if w in vocab_index:
            q_vec[vocab_index[w]] += 1
    for w in set(q_words):
        if w in vocab_index:
            q_vec[vocab_index[w]] *= idf[w]
            
    # Calculate Cosine Similarities
    scores = []
    q_norm = np.linalg.norm(q_vec)
    if q_norm == 0:
        return windows[0]
        
    for vec in win_vectors:
        v_norm = np.linalg.norm(vec)
        if v_norm == 0:
            scores.append(0.0)
        else:
            similarity = np.dot(q_vec, vec) / (q_norm * v_norm)
            scores.append(similarity)
            
    best_index = int(np.argmax(scores))
    best_score = scores[best_index]
    
    logger.info(f"RAG Retrieval: Best score = {best_score:.4f} at index {best_index}")
    if best_score > 0:
        return windows[best_index]
        
    # Soft match fallback if best_score is 0 (i.e. no exact keyword match)
    for window in windows:
        win_lower = window.lower()
        for word in q_words:
            if len(word) >= 3:
                # Check if the word is a substring of the window, or vice-versa
                if word in win_lower or any(win_word in word for win_word in win_lower.split() if len(win_word) >= 3):
                    logger.info(f"RAG Fallback: Found soft match for '{word}' in window")
                    return window
                    
    return ""  # Truly no matching context

def answer_question(question, transcript):
    """
    RAG QA pipeline:
    1. Retrieve the most relevant part of the transcript.
    2. Synthesize an answer (summarized context or context highlight).
    """
    if not transcript or len(transcript.strip()) == 0:
        return "I don't have any transcript text to answer questions from."
        
    # Get overlapping windows (paragraphs)
    windows = get_context_windows(transcript, window_size=4, step=2)
    if not windows:
        return "The transcript is too short to extract meaning."
        
    best_context = retrieve_best_context(question, windows)
    if not best_context:
        return "I couldn't find a specific section of the lecture that directly answers your question. Could you try rephrasing or asking about a different topic?"
    
    try:
        # Synthesize answer using BART summarization if context is long enough
        if len(best_context.split()) > 40:
            logger.info("Context is long; generating BART synthesized answer...")
            summary = summarize_text(best_context, min_length=20, max_length=100)
            if summary and len(summary.strip()) > 0:
                return f"**Summary:** {summary}\n\n**Matching source text from the lecture:**\n*\"{best_context}\"*"
        
        # Fallback to presenting the direct match if summarizer fails or context is short
        return f"According to the lecture:\n\n*\"{best_context}\"*"
        
    except Exception as e:
        logger.error(f"Error synthesizing answer: {e}")
        return f"Here is the most relevant section from the lecture:\n\n*\"{best_context}\"*"
