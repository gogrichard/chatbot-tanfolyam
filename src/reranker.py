"""Advanced Reranking with Cross-Encoder"""

from typing import List, Dict
import numpy as np


class CrossEncoderReranker:
    """
    Cross-encoder based reranking for better relevance
    Uses semantic similarity between query and documents
    """

    def __init__(self):
        # In production, you would use: sentence-transformers/ms-marco-MiniLM-L-6-v2
        # For now, we'll use a sophisticated heuristic-based approach
        self.use_advanced_scoring = True

    def rerank(self, query: str, documents: List[Dict], top_k: int = 5) -> List[Dict]:
        """
        Rerank documents using cross-encoder style scoring

        Args:
            query: Search query
            documents: List of retrieved documents with scores
            top_k: Number of documents to return

        Returns:
            Reranked list of documents
        """
        if not documents:
            return []

        # Score each document
        scored_docs = []
        for doc in documents:
            rerank_score = self._calculate_cross_encoder_score(query, doc)
            doc_copy = doc.copy()
            doc_copy['original_score'] = doc['score']
            doc_copy['rerank_score'] = rerank_score
            doc_copy['final_score'] = self._combine_scores(doc['score'], rerank_score)
            scored_docs.append(doc_copy)

        # Sort by final score
        scored_docs.sort(key=lambda x: x['final_score'], reverse=True)

        return scored_docs[:top_k]

    def _calculate_cross_encoder_score(self, query: str, document: Dict) -> float:
        """
        Calculate cross-encoder style score
        Simulates semantic similarity scoring
        """
        text = document['text'].lower()
        query_lower = query.lower()

        score = 0.0

        # 1. Exact phrase matching (highest weight)
        if query_lower in text:
            score += 0.4

        # 2. Word overlap scoring
        query_words = set(query_lower.split())
        text_words = set(text.split())

        if query_words:
            overlap = query_words.intersection(text_words)
            overlap_ratio = len(overlap) / len(query_words)
            score += overlap_ratio * 0.3

        # 3. Query word frequency in document
        query_word_freq = sum(text.count(word) for word in query_words) / len(text_words) if text_words else 0
        score += min(query_word_freq * 10, 0.2)  # Cap at 0.2

        # 4. Document length penalty/bonus
        optimal_length = 300  # tokens
        length_score = 1.0 - abs(document['tokens'] - optimal_length) / optimal_length
        length_score = max(0, length_score)
        score += length_score * 0.1

        return min(score, 1.0)  # Cap at 1.0

    def _combine_scores(self, vector_score: float, rerank_score: float) -> float:
        """
        Combine vector similarity and reranking scores

        Args:
            vector_score: Original vector similarity score
            rerank_score: Cross-encoder reranking score

        Returns:
            Combined final score
        """
        # Weighted combination: 60% reranking, 40% vector similarity
        final_score = (0.6 * rerank_score) + (0.4 * vector_score)
        return final_score


class HybridReranker:
    """
    Hybrid reranking combining multiple strategies
    """

    def __init__(self):
        self.cross_encoder = CrossEncoderReranker()

    def rerank(
        self,
        query: str,
        documents: List[Dict],
        top_k: int = 5,
        use_cross_encoder: bool = True
    ) -> List[Dict]:
        """
        Apply hybrid reranking strategy

        Args:
            query: Search query
            documents: Retrieved documents
            top_k: Number of results to return
            use_cross_encoder: Whether to use cross-encoder scoring

        Returns:
            Reranked documents
        """
        if not documents:
            return []

        if use_cross_encoder:
            # Use cross-encoder reranking
            reranked = self.cross_encoder.rerank(query, documents, top_k)
        else:
            # Simple score-based reranking
            reranked = self._simple_rerank(documents, top_k)

        return reranked

    def _simple_rerank(self, documents: List[Dict], top_k: int) -> List[Dict]:
        """Simple reranking based on score and length"""
        for doc in documents:
            length_bonus = min(doc['tokens'] / 500, 1.0) * 0.1
            doc['final_score'] = doc['score'] + length_bonus

        documents.sort(key=lambda x: x['final_score'], reverse=True)
        return documents[:top_k]

    def compare_reranking_methods(self, query: str, documents: List[Dict]) -> Dict:
        """
        Compare different reranking methods

        Returns:
            Comparison metrics
        """
        if not documents:
            return {
                'cross_encoder': [],
                'simple': [],
                'score_difference': 0
            }

        # Rerank with both methods
        cross_encoder_results = self.cross_encoder.rerank(query, documents, len(documents))
        simple_results = self._simple_rerank(documents.copy(), len(documents))

        # Calculate differences
        cross_encoder_order = [doc['chunk_id'] for doc in cross_encoder_results]
        simple_order = [doc['chunk_id'] for doc in simple_results]

        # Count position changes
        position_changes = sum(
            1 for i, chunk_id in enumerate(cross_encoder_order)
            if i < len(simple_order) and chunk_id != simple_order[i]
        )

        # Average score improvement
        avg_cross_score = np.mean([doc['final_score'] for doc in cross_encoder_results[:5]])
        avg_simple_score = np.mean([doc.get('final_score', doc['score']) for doc in simple_results[:5]])

        return {
            'cross_encoder_top5': [
                {
                    'chunk_id': doc['chunk_id'],
                    'original_score': doc.get('original_score', doc['score']),
                    'rerank_score': doc.get('rerank_score', 0),
                    'final_score': doc['final_score']
                }
                for doc in cross_encoder_results[:5]
            ],
            'simple_top5': [
                {
                    'chunk_id': doc['chunk_id'],
                    'score': doc['score'],
                    'final_score': doc.get('final_score', doc['score'])
                }
                for doc in simple_results[:5]
            ],
            'position_changes': position_changes,
            'score_improvement': round(avg_cross_score - avg_simple_score, 4),
            'cross_encoder_avg_score': round(avg_cross_score, 4),
            'simple_avg_score': round(avg_simple_score, 4)
        }
