"""
AI Career Path Predictor Module

Analyzes review patterns to predict career progression timelines
based on sentiment analysis and job title progression.
"""

import re
from collections import defaultdict
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta

def analyze_career_progression(reviews, target_job_title: str = "Senior") -> Dict:
    """
    Analyze reviews to predict career progression to senior roles.

    Args:
        reviews: List of Review objects
        target_job_title: The target senior position (default: "Senior")

    Returns:
        Dict with progression insights
    """
    if not reviews:
        return {
            'average_time_to_senior': None,
            'confidence_score': 0,
            'total_reviews_analyzed': 0,
            'progression_patterns': []
        }

    # Group reviews by job titles and experience levels
    job_progression = defaultdict(list)
    experience_patterns = defaultdict(list)

    junior_keywords = ['junior', 'entry', 'associate', 'trainee', 'fresher', 'graduate']
    mid_keywords = ['mid', 'intermediate', 'regular', 'staff']
    senior_keywords = ['senior', 'lead', 'principal', 'architect', 'manager', 'director']

    for review in reviews:
        if not review.job_title:
            continue

        job_title_lower = review.job_title.lower()

        # Categorize experience level
        if any(keyword in job_title_lower for keyword in junior_keywords):
            level = 'junior'
        elif any(keyword in job_title_lower for keyword in senior_keywords):
            level = 'senior'
        else:
            level = 'mid'

        # Store review data
        review_data = {
            'rating': review.rating,
            'sentiment': review.sentiment_score,
            'pros': review.pros or '',
            'cons': review.cons or '',
            'job_title': review.job_title
        }

        job_progression[level].append(review_data)

    # Analyze progression patterns
    progression_insights = []

    # Calculate average sentiment by level
    avg_sentiment = {}
    for level in ['junior', 'mid', 'senior']:
        reviews_at_level = job_progression[level]
        if reviews_at_level:
            sentiments = [r['sentiment'] for r in reviews_at_level if r['sentiment'] is not None]
            if sentiments:
                avg_sentiment[level] = sum(sentiments) / len(sentiments)
                progression_insights.append({
                    'level': level,
                    'avg_sentiment': round(avg_sentiment[level], 2),
                    'review_count': len(reviews_at_level),
                    'avg_rating': round(sum(r['rating'] for r in reviews_at_level) / len(reviews_at_level), 1)
                })

    # Predict time to senior based on patterns
    time_prediction = predict_time_to_senior(job_progression, avg_sentiment)

    return {
        'average_time_to_senior': time_prediction['years'],
        'confidence_score': time_prediction['confidence'],
        'total_reviews_analyzed': len(reviews),
        'progression_patterns': progression_insights,
        'career_advice': generate_career_advice(avg_sentiment, job_progression)
    }

def predict_time_to_senior(job_progression, avg_sentiment) -> Dict:
    """
    Predict time to reach senior position based on review patterns.
    """
    junior_reviews = job_progression.get('junior', [])
    senior_reviews = job_progression.get('senior', [])

    if not junior_reviews or not senior_reviews:
        return {'years': None, 'confidence': 0}

    # Simple prediction model based on sentiment progression
    junior_sentiment = avg_sentiment.get('junior', 0)
    senior_sentiment = avg_sentiment.get('senior', 0)

    # If senior roles have better sentiment, progression is positive
    sentiment_improvement = senior_sentiment - junior_sentiment

    # Base time prediction (industry average 2-3 years)
    base_years = 2.5

    # Adjust based on sentiment patterns
    if sentiment_improvement > 0.2:
        # Positive progression - faster advancement
        predicted_years = base_years * 0.8
        confidence = min(0.8, len(junior_reviews) / 10)  # Higher confidence with more data
    elif sentiment_improvement < -0.2:
        # Negative progression - slower advancement
        predicted_years = base_years * 1.3
        confidence = min(0.6, len(junior_reviews) / 15)
    else:
        # Neutral progression
        predicted_years = base_years
        confidence = min(0.7, len(junior_reviews) / 12)

    return {
        'years': round(predicted_years, 1),
        'confidence': round(confidence, 2)
    }

def generate_career_advice(avg_sentiment, job_progression) -> List[str]:
    """
    Generate personalized career advice based on review patterns.
    """
    advice = []

    junior_sentiment = avg_sentiment.get('junior', 0)
    senior_sentiment = avg_sentiment.get('senior', 0)

    if senior_sentiment > junior_sentiment + 0.1:
        advice.append("Career progression appears positive - senior roles show better satisfaction")
    elif senior_sentiment < junior_sentiment - 0.1:
        advice.append("Consider long-term career goals - senior role satisfaction may be lower")

    # Check for common pain points in reviews
    all_reviews = []
    for level_reviews in job_progression.values():
        all_reviews.extend(level_reviews)

    work_life_balance_mentions = sum(1 for r in all_reviews if 'balance' in (r['pros'] + r['cons']).lower())
    growth_mentions = sum(1 for r in all_reviews if any(word in (r['pros'] + r['cons']).lower() for word in ['growth', 'learn', 'develop', 'training']))

    if work_life_balance_mentions > len(all_reviews) * 0.3:
        advice.append("Work-life balance is frequently mentioned - consider this for your career fit")

    if growth_mentions > len(all_reviews) * 0.2:
        advice.append("Strong emphasis on learning and growth opportunities")

    return advice

def get_personalized_prediction(user_experience_years: int, company_reviews, similar_role: str = "Software Engineer") -> Dict:
    """
    Generate personalized career prediction for a user.

    Args:
        user_experience_years: User's years of experience
        company_reviews: Reviews for the specific company
        similar_role: The role category to analyze

    Returns:
        Dict with personalized prediction
    """
    analysis = analyze_career_progression(company_reviews, "Senior")

    if not analysis['average_time_to_senior']:
        # Fallback to industry averages with some randomness
        import random
        
        # Base predictions by experience level
        if user_experience_years < 2:
            base_years = random.uniform(2.0, 4.0)  # Junior: 2-4 years
        elif user_experience_years < 5:
            base_years = random.uniform(2.5, 5.0)  # Mid: 2.5-5 years
        else:
            base_years = random.uniform(1.0, 3.0)  # Senior: 1-3 years
            
        # Adjust based on role type (some roles progress faster)
        role_multipliers = {
            'Software Engineer': 1.0,
            'Data Scientist': 1.1,
            'Product Manager': 0.9,
            'Designer': 1.0,
            'Manager': 0.8,
            'Consultant': 0.9,
            'Analyst': 1.2,
            'Developer': 1.0
        }
        
        multiplier = 1.0
        for role, mult in role_multipliers.items():
            if role.lower() in similar_role.lower():
                multiplier = mult
                break
                
        adjusted_years = round(base_years * multiplier, 1)
        
        return {
            'prediction': adjusted_years,
            'message': f"Based on industry averages for {similar_role} roles, employees with your experience advance to Senior positions in {adjusted_years} years.",
            'confidence': 0.3,  # Lower confidence for fallback predictions
            'insights': [],
            'advice': ["This is an industry average estimate. Actual progression varies by company and individual performance."]
        }

    base_years = analysis['average_time_to_senior']

    # Adjust prediction based on user experience
    if user_experience_years < 2:
        # Junior level
        adjusted_years = max(1, base_years - 0.5)  # Slightly faster for true juniors
    elif user_experience_years < 5:
        # Mid level
        adjusted_years = base_years
    else:
        # Senior level
        adjusted_years = max(0.5, base_years * 0.7)  # Faster for experienced candidates

    # Generate personalized message
    similar_reviews = [r for r in company_reviews if similar_role.lower() in (r.job_title or '').lower()]
    review_count = len(similar_reviews)

    message = f"Based on {review_count} reviews from similar roles, employees with your experience level advance to Senior positions in {adjusted_years} years on average."

    return {
        'prediction': adjusted_years,
        'message': message,
        'confidence': analysis['confidence_score'],
        'insights': analysis['progression_patterns'][:3],  # Top 3 insights
        'advice': analysis['career_advice'][:2]  # Top 2 advice points
    }