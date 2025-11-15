"""User Feedback Collection and Analysis Service"""

from datetime import datetime
from typing import Dict, List
import json
import os


class FeedbackService:
    """Handles user feedback collection and analysis"""

    def __init__(self):
        self.feedback_file = "feedback_data.json"
        self.feedbacks = []
        self.load_feedback()

    def load_feedback(self):
        """Load feedback from file"""
        if os.path.exists(self.feedback_file):
            try:
                with open(self.feedback_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.feedbacks = data.get('feedbacks', [])
            except:
                self.feedbacks = []

    def save_feedback(self):
        """Save feedback to file"""
        try:
            with open(self.feedback_file, 'w', encoding='utf-8') as f:
                json.dump({'feedbacks': self.feedbacks}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving feedback: {e}")

    def add_feedback(
        self,
        query_id: str,
        session_id: str,
        question: str,
        answer: str,
        rating: int,
        feedback_text: str = None,
        helpful: bool = None,
        accurate: bool = None,
        complete: bool = None
    ) -> dict:
        """Add user feedback for a query"""

        feedback_data = {
            'id': f"feedback_{datetime.now().timestamp()}",
            'timestamp': datetime.now().isoformat(),
            'query_id': query_id,
            'session_id': session_id,
            'question': question,
            'answer': answer[:500],  # Store first 500 chars
            'rating': rating,  # 1-5 scale
            'feedback_text': feedback_text,
            'dimensions': {
                'helpful': helpful,  # True/False/None
                'accurate': accurate,
                'complete': complete
            }
        }

        self.feedbacks.append(feedback_data)
        self.save_feedback()

        return feedback_data

    def get_feedback_stats(self) -> dict:
        """Get aggregated feedback statistics"""
        if not self.feedbacks:
            return {
                'total_feedback': 0,
                'avg_rating': 0,
                'rating_distribution': {},
                'helpful_rate': 0,
                'accurate_rate': 0,
                'complete_rate': 0,
                'recent_feedback': []
            }

        total = len(self.feedbacks)
        ratings = [f['rating'] for f in self.feedbacks if f['rating']]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0

        # Rating distribution
        rating_dist = {i: 0 for i in range(1, 6)}
        for rating in ratings:
            rating_dist[rating] = rating_dist.get(rating, 0) + 1

        # Dimension rates
        helpful_count = sum(1 for f in self.feedbacks if f['dimensions']['helpful'] is True)
        accurate_count = sum(1 for f in self.feedbacks if f['dimensions']['accurate'] is True)
        complete_count = sum(1 for f in self.feedbacks if f['dimensions']['complete'] is True)

        helpful_total = sum(1 for f in self.feedbacks if f['dimensions']['helpful'] is not None)
        accurate_total = sum(1 for f in self.feedbacks if f['dimensions']['accurate'] is not None)
        complete_total = sum(1 for f in self.feedbacks if f['dimensions']['complete'] is not None)

        helpful_rate = helpful_count / helpful_total if helpful_total > 0 else 0
        accurate_rate = accurate_count / accurate_total if accurate_total > 0 else 0
        complete_rate = complete_count / complete_total if complete_total > 0 else 0

        # Recent feedback
        recent = sorted(self.feedbacks, key=lambda x: x['timestamp'], reverse=True)[:10]

        return {
            'total_feedback': total,
            'avg_rating': round(avg_rating, 2),
            'rating_distribution': rating_dist,
            'helpful_rate': round(helpful_rate * 100, 1),
            'accurate_rate': round(accurate_rate * 100, 1),
            'complete_rate': round(complete_rate * 100, 1),
            'recent_feedback': [
                {
                    'timestamp': f['timestamp'],
                    'question': f['question'][:100] + '...' if len(f['question']) > 100 else f['question'],
                    'rating': f['rating'],
                    'feedback_text': f['feedback_text']
                }
                for f in recent
            ]
        }

    def get_negative_feedback(self, rating_threshold: int = 2) -> List[dict]:
        """Get feedback with low ratings for analysis"""
        return [
            f for f in self.feedbacks
            if f['rating'] and f['rating'] <= rating_threshold
        ]

    def analyze_feedback_trends(self) -> dict:
        """Analyze feedback trends over time"""
        if not self.feedbacks:
            return {
                'trend': 'no_data',
                'improving': False,
                'avg_rating_last_10': 0,
                'avg_rating_overall': 0
            }

        # Sort by timestamp
        sorted_feedback = sorted(self.feedbacks, key=lambda x: x['timestamp'])

        # Last 10 feedback items
        last_10 = sorted_feedback[-10:] if len(sorted_feedback) >= 10 else sorted_feedback
        ratings_last_10 = [f['rating'] for f in last_10 if f['rating']]
        avg_last_10 = sum(ratings_last_10) / len(ratings_last_10) if ratings_last_10 else 0

        # Overall average
        all_ratings = [f['rating'] for f in self.feedbacks if f['rating']]
        avg_overall = sum(all_ratings) / len(all_ratings) if all_ratings else 0

        improving = avg_last_10 > avg_overall

        return {
            'trend': 'improving' if improving else 'declining',
            'improving': improving,
            'avg_rating_last_10': round(avg_last_10, 2),
            'avg_rating_overall': round(avg_overall, 2),
            'change': round(avg_last_10 - avg_overall, 2)
        }
