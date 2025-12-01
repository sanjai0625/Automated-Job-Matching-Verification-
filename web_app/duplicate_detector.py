from collections import Counter
import re
import math
# The 'db' connection object passed to the main function is a MySQL connection.
# We don't need to import mysql.connector here, but we ensure we use its methods.

# --- Text Comparison Utilities (Cosine Similarity) ---

def get_word_frequency(text):
    """Calculates the frequency of words in a text after simple cleanup."""
    # Convert to lowercase and remove non-alphanumeric characters
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    words = text.split()
    return Counter(words)

def cosine_similarity(dict1, dict2):
    """Calculates the cosine similarity between two word frequency dictionaries."""
    
    # 1. Get the union of all unique words (intersection for the dot product)
    intersection = set(dict1.keys()) & set(dict2.keys())
    
    # 2. Calculate the dot product (numerator)
    dot_product = sum(dict1[word] * dict2[word] for word in intersection)
    
    # 3. Calculate the magnitude of each vector (denominator)
    magnitude1 = math.sqrt(sum(dict1[word]**2 for word in dict1.keys()))
    magnitude2 = math.sqrt(sum(dict2[word]**2 for word in dict2.keys()))
    
    # 4. Calculate similarity
    if magnitude1 == 0 or magnitude2 == 0:
        return 0 # Avoid division by zero
    return dot_product / (magnitude1 * magnitude2)

# --- Main Logic ---

def is_duplicate_review(db, user_id, company_id, new_review_text, threshold=0.85):
    """
    Checks if the new review is a duplicate (above the similarity threshold) 
    of any previous review by the same user for the same company.
    """
    cursor = None
    try:
        # CRITICAL FIXES: 
        # 1. Use dictionary=True for column access by name.
        # 2. Use MySQL's cursor() method.
        cursor = db.cursor(dictionary=True) 
        
        # CRITICAL FIX: Use MySQL placeholder %s instead of SQLite's ?
        # Fetch all existing reviews by this user for this company
        cursor.execute(
            'SELECT review_text FROM reviews WHERE user_id = %s AND company_id = %s', 
            (user_id, company_id) # Arguments are passed as a tuple
        )
        existing_reviews = cursor.fetchall()

        if not existing_reviews:
            return False

        new_review_vector = get_word_frequency(new_review_text)

        for row in existing_reviews:
            # Access 'review_text' using the dictionary key
            existing_text = row['review_text'] 
            
            existing_review_vector = get_word_frequency(existing_text)
            
            similarity = cosine_similarity(new_review_vector, existing_review_vector)
            
            if similarity >= threshold:
                print(f"DUPLICATE DETECTED: Similarity score {similarity:.2f} is above threshold {threshold}")
                return True

        return False

    except Exception as e:
        print(f"Error checking for duplicate reviews: {e}")
        return False
    finally:
        if cursor:
            cursor.close()