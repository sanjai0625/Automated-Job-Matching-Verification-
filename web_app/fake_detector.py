import re

def calculate_fake_score(review_text):
    """
    Calculates a simple, heuristic 'fake score' based on characteristics 
    that sometimes indicate low-effort or non-genuine reviews.
    
    The score is between 0 (likely genuine) and 1 (likely fake).
    
    Heuristics include:
    1. Length: Very short reviews score higher for "fake".
    2. Punctuation: Excessive, non-standard punctuation (e.g., !!!, ???) scores higher.
    3. Repetition: Simple repeated words (Good good good) scores higher.
    """
    
    score = 0.0
    text_length = len(review_text)
    
    # --- Heuristic 1: Length Penalty ---
    # Max 0.3 penalty
    if text_length < 20:
        score += 0.3 
    elif text_length < 50:
        score += 0.1 
        
    # --- Heuristic 2: Excessive Punctuation ---
    # Look for sequences of ! or ? (more than 2 in a row). Max 0.3 penalty.
    excessive_punc_count = len(re.findall(r'[!?]{3,}', review_text))
    score += min(excessive_punc_count * 0.1, 0.3)
    
    # --- Heuristic 3: Simple Repetition ---
    # Look for the same word repeated consecutively (e.g., good good). Max 0.4 penalty.
    # r'(\w+)\s+\1' matches any word (\w+), followed by whitespace (\s+), followed by the same word (\1)
    repeated_word_count = len(re.findall(r'(\w+)\s+\1', review_text.lower()))
    score += min(repeated_word_count * 0.2, 0.4)
    
    # Ensure score stays between 0 and 1
    return min(1.0, max(0.0, score))