import random

def analyze_sentiment(text):
    """
    Analyzes the sentiment of the provided text using a simple keyword heuristic.
    
    Returns a dictionary containing:
    - 'label': A simple sentiment label ('POSITIVE', 'NEUTRAL', or 'NEGATIVE').
    - 'score': A confidence score (0.0 to 1.0) for the labeled sentiment.
    """
    
    text_lower = text.lower()
    
    # --- Simple Heuristic-Based Sentiment Analysis Placeholder ---
    
    # Check for strong positive keywords
    positive_keywords = ['great', 'excellent', 'amazing', 'happy', 'love', 'wonderful', 'best company']
    if any(word in text_lower for word in positive_keywords):
        return {'label': 'POSITIVE', 'score': 0.85}

    # Check for strong negative keywords
    negative_keywords = ['bad', 'terrible', 'awful', 'poor', 'worst', 'disappointed', 'nightmare']
    if any(word in text_lower for word in negative_keywords):
        return {'label': 'NEGATIVE', 'score': 0.85}

    # Check for mixed or moderate terms
    if 'okay' in text_lower or 'average' in text_lower or 'neutral' in text_lower:
        return {'label': 'NEUTRAL', 'score': 0.7}

    # If no strong keywords, rely on a simple fallback 
    if 'good' in text_lower or 'nice' in text_lower:
        return {'label': 'POSITIVE', 'score': 0.7}
    elif 'needs improvement' in text_lower or 'challenging' in text_lower or 'difficult' in text_lower:
        return {'label': 'NEGATIVE', 'score': 0.7}
        
    # Default: Neutral/Slightly positive
    return {'label': 'NEUTRAL', 'score': 0.5}

def analyze_fake_score(text):
    """
    Simulates a machine learning model for detecting potential review fakeness.
    
    In a real application, this might check for repetitive phrases,
    excessively emotional language for short text, or user posting patterns.
    
    Returns a float score (0.0 to 1.0) where 1.0 means highly likely to be fake.
    """
    # Placeholder Logic:
    
    # 1. Very short reviews might be fake or low-effort
    if len(text) < 15:
        return 0.8 # High fake score
        
    # 2. Reviews containing obvious sales pitch words might be fake
    sales_pitch_keywords = ['invest now', 'buy immediately', '100% success', 'unbelievable deal']
    if any(word in text.lower() for word in sales_pitch_keywords):
        return 0.9
        
    # 3. Very long, generic, or bland reviews might be less genuine
    if len(text) > 500:
        return 0.65 # Moderate fake score
        
    # Default: Low likelihood of being fake
    return round(random.uniform(0.1, 0.3), 4)

def get_sentiment_icon(sentiment_label):
    """Returns a simple emoji icon based on the sentiment label."""
    if sentiment_label == 'POSITIVE':
        return '😄'
    elif sentiment_label == 'NEGATIVE':
        return '😡'
    else:
        return '😐'