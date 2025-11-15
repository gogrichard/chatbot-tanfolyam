from datetime import datetime
from typing import Dict, List
import json
import os


class MonitoringService:
    """Handles monitoring and metrics collection"""
    
    def __init__(self):
        self.metrics_file = "monitoring_data.json"
        self.queries = []
        self.load_metrics()
    
    def load_metrics(self):
        """Load metrics from file"""
        if os.path.exists(self.metrics_file):
            try:
                with open(self.metrics_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.queries = data.get('queries', [])
            except:
                self.queries = []
    
    def save_metrics(self):
        """Save metrics to file"""
        try:
            with open(self.metrics_file, 'w', encoding='utf-8') as f:
                json.dump({'queries': self.queries}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving metrics: {e}")
    
    def log_query(
        self,
        question: str,
        answer: str,
        retrieval_time: float,
        first_token_time: float,
        total_time: float,
        num_chunks: int,
        session_id: str
    ):
        """Log a query with all metrics"""
        
        # Estimate tokens (rough approximation)
        input_tokens = len(question.split()) * 1.3
        output_tokens = len(answer.split()) * 1.3
        
        # Estimate costs (GPT-4-turbo pricing)
        input_cost = (input_tokens / 1000) * 0.01  # $0.01 per 1K tokens
        output_cost = (output_tokens / 1000) * 0.03  # $0.03 per 1K tokens
        embedding_cost = 0.0001  # Small cost for embedding
        
        total_cost = input_cost + output_cost + embedding_cost
        
        query_data = {
            'timestamp': datetime.now().isoformat(),
            'session_id': session_id,
            'question': question,
            'answer': answer,
            'metrics': {
                'retrieval_time': retrieval_time,
                'first_token_time': first_token_time,
                'total_time': total_time,
                'num_chunks': num_chunks
            },
            'tokens': {
                'input': int(input_tokens),
                'output': int(output_tokens),
                'total': int(input_tokens + output_tokens)
            },
            'cost': {
                'input': input_cost,
                'output': output_cost,
                'embedding': embedding_cost,
                'total': total_cost
            }
        }
        
        self.queries.append(query_data)
        self.save_metrics()
    
    def get_metrics(self) -> Dict:
        """Get aggregated metrics"""
        if not self.queries:
            return {
                'total_queries': 0,
                'total_cost': 0,
                'avg_response_time': 0,
                'avg_first_token_time': 0,
                'total_tokens': 0
            }
        
        total_cost = sum(q['cost']['total'] for q in self.queries)
        avg_response_time = sum(q['metrics']['total_time'] for q in self.queries) / len(self.queries)
        avg_first_token = sum(q['metrics']['first_token_time'] for q in self.queries if q['metrics']['first_token_time']) / len(self.queries)
        total_tokens = sum(q['tokens']['total'] for q in self.queries)
        
        # Recent queries (last 10)
        recent_queries = self.queries[-10:]
        
        return {
            'total_queries': len(self.queries),
            'total_cost': round(total_cost, 4),
            'avg_response_time': round(avg_response_time, 2),
            'avg_first_token_time': round(avg_first_token, 2),
            'total_tokens': total_tokens,
            'recent_queries': [
                {
                    'timestamp': q['timestamp'],
                    'question': q['question'][:100] + '...' if len(q['question']) > 100 else q['question'],
                    'response_time': q['metrics']['total_time'],
                    'cost': q['cost']['total']
                }
                for q in recent_queries
            ]
        }
