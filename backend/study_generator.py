"""
Study Material Generator Module
Generates multiple-choice quizzes and flipping flashcards from the lecture transcript
"""
import logging
import re
import random

logger = logging.getLogger(__name__)

# List of stopwords to filter out of concept candidates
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

# Definition indicators
DEFINITION_PATTERNS = [
    r'\b([a-zA-Z\s\-]{3,30})\b\s+is\s+defined\s+as\s+([^.?!]+)',
    r'\b([a-zA-Z\s\-]{3,30})\b\s+refers\s+to\s+([^.?!]+)',
    r'\b([a-zA-Z\s\-]{3,30})\b\s+is\s+the\s+process\s+of\s+([^.?!]+)',
    r'\b([a-zA-Z\s\-]{3,30})\b\s+is\s+an?\s+([a-zA-Z\s\-]+[^.?!]+)',
    r'\b([a-zA-Z\s\-]{3,30})\b\s+means\s+([^.?!]+)'
]

def extract_sentences(text):
    """Split text into sentences"""
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if len(s.strip()) > 10]
    if len(sentences) <= 1:
        # Fallback: Split by word count if no punctuation
        words = text.split()
        if len(words) > 40:
            sentences = []
            segment_len = 15
            for i in range(0, len(words), segment_len):
                sentences.append(" ".join(words[i:i+segment_len]))
    return sentences

def generate_study_materials(transcript):
    """
    Main generator method.
    Analyzes the transcript, extracts concepts and definitions, 
    and generates flashcards and multiple choice quizzes.
    """
    if not transcript or len(transcript.strip()) == 0:
        return {'flashcards': [], 'quiz': []}
        
    sentences = extract_sentences(transcript)
    
    # 1. Extract definitions & concepts using regex patterns
    found_concepts = []  # List of dicts: {concept, definition, sentence}
    
    for sentence in sentences:
        for pattern in DEFINITION_PATTERNS:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                concept = match.group(1).strip()
                definition = match.group(2).strip()
                
                # Filter out garbage concepts (e.g. stopwords or pronouns like "this is an example")
                concept_words = concept.lower().split()
                if any(w in STOPWORDS for w in concept_words) or len(concept_words) > 4:
                    continue
                
                # Avoid duplicates
                if not any(c['concept'].lower() == concept.lower() for c in found_concepts):
                    found_concepts.append({
                        'concept': concept.title(),
                        'definition': f"Is {definition}.",
                        'sentence': sentence
                    })
                    break  # Found match for this sentence, go to next sentence
                    
    # 2. Fallback: If no concepts are found, let's extract capitalized noun candidates
    if len(found_concepts) < 3:
        # Scan for sentences with interesting structure
        for sentence in sentences:
            # Look for words starting with a capital letter (not at the beginning of the sentence)
            words = re.findall(r'\b[A-Z][a-z]+\b', sentence)
            candidate_words = [w for w in words if w.lower() not in STOPWORDS]
            
            if candidate_words and len(sentence) > 30:
                concept = candidate_words[0]
                # Synthesize a pseudo definition from the sentence
                definition = sentence
                if not any(c['concept'].lower() == concept.lower() for c in found_concepts):
                    found_concepts.append({
                        'concept': concept,
                        'definition': sentence,
                        'sentence': sentence
                    })
                    
    # 3. Create Flashcards
    flashcards = []
    for item in found_concepts:
        flashcards.append({
            'front': f"What is {item['concept']}?",
            'back': item['definition']
        })
        
    # 4. Create Quiz Questions (MCQs)
    quiz = []
    all_concepts = [item['concept'] for item in found_concepts]
    
    # We need at least 4 concepts to generate realistic MCQs with distractors
    # If we have fewer than 4, let's add some default generic computer science / learning terms
    default_distractors = ["Supervised Learning", "Neural Network", "Model Training", "Algorithm Efficiency", "Gradient Descent", "Data Preprocessing"]
    
    for item in found_concepts:
        correct_answer = item['concept']
        
        # Build options
        distractors = [c for c in all_concepts if c != correct_answer]
        # Mix in default distractors to make sure we have enough
        for d in default_distractors:
            if d != correct_answer and d not in distractors:
                distractors.append(d)
                
        random.shuffle(distractors)
        options = distractors[:3] + [correct_answer]
        random.shuffle(options)
        
        correct_idx = options.index(correct_answer)
        
        # Create a fill-in-the-blank question or a direct query
        # Let's replace the concept word in the sentence with blanks
        pattern = re.compile(re.escape(correct_answer), re.IGNORECASE)
        question_text = pattern.sub("_________", item['sentence'])
        
        # If the replacement didn't work (e.g. case mismatch not caught by regex), build a standard question
        if "_________" not in question_text:
            question_text = f"Which concept is described by: \"{item['definition']}\"?"
            
        quiz.append({
            'question': question_text,
            'options': options,
            'correct': correct_idx,
            'explanation': f"The correct answer is {correct_answer}. The lecture mentions: \"{item['sentence']}\""
        })
        
    # Shuffle study materials
    random.shuffle(flashcards)
    random.shuffle(quiz)
    
    # Limit output to reasonable sizes
    return {
        'flashcards': flashcards[:8],  # Max 8 flashcards
        'quiz': quiz[:6]              # Max 6 quiz questions
    }
