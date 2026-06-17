"""
Topic Extractor Module
Generates a hierarchical JSON structure representing main lecture topics and details
"""
import logging
import re

logger = logging.getLogger(__name__)

# Topic division markers
TOPIC_MARKERS = [
    r'\bfirstly\b', r'\bfirst\b', r'\bsecondly\b', r'\bsecond\b', r'\bthirdly\b', r'\bthird\b',
    r'\bnext\b', r'\bthen\b', r'\bfinally\b', r'\blastly\b', r'\bconclude\b', r'\bconclusion\b',
    r'\bin\s+addition\b', r'\bfurthermore\b', r'\bmoreover\b', r'\bnow\b', r'\bintroducing\b'
]

def extract_topics(transcript, title="Lecture Overview"):
    """
    Parses the lecture transcript to extract a hierarchy of topics and sub-details.
    Returns a JSON-compatible tree structure:
    {
      "name": "Title",
      "children": [
        {
          "name": "Topic 1",
          "children": [{"name": "Subtopic A"}, ...]
        }, ...
      ]
    }
    """
    if not transcript or len(transcript.strip()) == 0:
        return {"name": title, "children": []}
        
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', transcript) if len(s.strip()) > 8]
    if len(sentences) <= 1:
        # Fallback: Split by word count if no punctuation
        words = transcript.split()
        if len(words) > 40:
            sentences = []
            segment_len = 15
            for i in range(0, len(words), segment_len):
                sentences.append(" ".join(words[i:i+segment_len]))
    
    # We will build topics by grouping sentences around transition words or paragraphs.
    topics = []
    current_topic = None
    current_subtopics = []
    
    for sentence in sentences:
        # Check if sentence contains any topic transition marker
        is_transition = False
        marker_found = ""
        for marker in TOPIC_MARKERS:
            if re.search(marker, sentence, re.IGNORECASE):
                is_transition = True
                # Extract clean marker text for logging/structuring
                marker_found = marker.replace(r'\b', '').replace(r'\s+', ' ').strip().title()
                break
                
        if is_transition or not current_topic:
            # If we had a previous topic, save it
            if current_topic:
                # Deduplicate subtopics
                uniq_subs = []
                for sub in current_subtopics:
                    if sub not in uniq_subs:
                        uniq_subs.append(sub)
                topics.append({
                    "name": current_topic,
                    "children": [{"name": sub} for sub in uniq_subs[:4]]  # Max 4 subtopics per topic
                })
            
            # Start a new topic
            # Get the first 6-8 words of the sentence as the topic name
            words = sentence.split()
            topic_name = " ".join(words[:6])
            if len(words) > 6:
                topic_name += "..."
                
            # If transition marker found, prepend it
            if marker_found:
                current_topic = f"{marker_found}: {topic_name}"
            else:
                current_topic = topic_name
                
            current_subtopics = []
            
            # Add the rest of the sentence (or a summary detail) as a subtopic
            if len(words) > 6:
                detail = " ".join(words[6:18])
                if len(words) > 18:
                    detail += "..."
                current_subtopics.append(detail)
        else:
            # Add details to the current active topic
            words = sentence.split()
            if len(words) > 3:
                detail = " ".join(words[:12])
                if len(words) > 12:
                    detail += "..."
                current_subtopics.append(detail)
                
    # Save the last topic
    if current_topic:
        uniq_subs = []
        for sub in current_subtopics:
            if sub not in uniq_subs:
                uniq_subs.append(sub)
        topics.append({
            "name": current_topic,
            "children": [{"name": sub} for sub in uniq_subs[:4]]
        })
        
    # If we ended up with zero topics (e.g. text too short or couldn't parse), build a fallback tree
    if not topics:
        words = transcript.split()
        fallback_children = []
        for i in range(0, len(words), 10):
            chunk = " ".join(words[i:i+8])
            if chunk:
                fallback_children.append({"name": chunk + "..."})
        topics = [{
            "name": "General Overview",
            "children": fallback_children[:5]
        }]
        
    return {
        "name": title,
        "children": topics[:6]  # Max 6 main topics
    }
