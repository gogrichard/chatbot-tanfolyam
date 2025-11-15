from typing import List, Dict
from src.embeddings import EmbeddingService
from src.vector_store import VectorStore
from src.reranker import HybridReranker


class Retriever:
    """Handles document retrieval and reranking"""

    def __init__(self, vector_store: VectorStore, use_advanced_reranking: bool = True):
        self.vector_store = vector_store
        self.embedding_service = EmbeddingService()
        self.use_advanced_reranking = use_advanced_reranking
        self.reranker = HybridReranker() if use_advanced_reranking else None

    def retrieve(self, query: str, top_k: int = 5, score_threshold: float = 0.5) -> List[Dict]:  # 0.7 helyett 0.5
        """
        Retrieve relevant documents for a query
        Returns list of dicts with text, score, and metadata
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.generate_embedding(query)

            # Search in vector store
            results = self.vector_store.search(
                query_vector=query_embedding,
                top_k=top_k * 2,  # Get more for reranking
                score_threshold=score_threshold
            )

            # Convert to dict format
            retrieved_docs = []
            for result in results:
                retrieved_docs.append({
                    'text': result.payload['text'],
                    'score': result.score,
                    'chunk_id': result.payload['chunk_id'],
                    'chunk_index': result.payload['chunk_index'],
                    'tokens': result.payload['tokens']
                })

            # Rerank with advanced or simple method
            if self.use_advanced_reranking and self.reranker:
                reranked = self.reranker.rerank(query, retrieved_docs, top_k, use_cross_encoder=True)
            else:
                reranked = self._rerank(query, retrieved_docs)
                reranked = reranked[:top_k]

            return reranked

        except Exception as e:
            print(f"Error retrieving documents: {e}")
            return []
    
    def _rerank(self, query: str, documents: List[Dict]) -> List[Dict]:
        """
        Rerank documents based on additional criteria
        For now, just return sorted by score, but this can be enhanced
        with cross-encoder or other reranking methods
        """
        # Simple reranking: sort by score and prefer longer chunks
        def rerank_score(doc):
            # Combine similarity score with length preference
            length_bonus = min(doc['tokens'] / 500, 1.0) * 0.1
            return doc['score'] + length_bonus
        
        documents.sort(key=rerank_score, reverse=True)
        return documents
    
    def retrieve_with_metadata(self, query: str, top_k: int = 5) -> Dict:
        """Retrieve documents with additional metadata"""
        docs = self.retrieve(query, top_k)

        return {
            'documents': docs,
            'query': query,
            'num_results': len(docs),
            'avg_score': sum(d.get('final_score', d['score']) for d in docs) / len(docs) if docs else 0,
            'reranking_method': 'cross_encoder' if self.use_advanced_reranking else 'simple'
        }

    def compare_reranking_methods(self, query: str, top_k: int = 5) -> Dict:
        """
        Compare simple vs advanced reranking methods

        Returns:
            Comparison metrics and results
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.generate_embedding(query)

            # Search in vector store
            results = self.vector_store.search(
                query_vector=query_embedding,
                top_k=top_k * 2,
                score_threshold=0.5
            )

            # Convert to dict format
            retrieved_docs = []
            for result in results:
                retrieved_docs.append({
                    'text': result.payload['text'],
                    'score': result.score,
                    'chunk_id': result.payload['chunk_id'],
                    'chunk_index': result.payload['chunk_index'],
                    'tokens': result.payload['tokens']
                })

            if self.reranker:
                comparison = self.reranker.compare_reranking_methods(query, retrieved_docs)
                return comparison
            else:
                return {'error': 'Advanced reranking not enabled'}

        except Exception as e:
            print(f"Error comparing reranking methods: {e}")
            return {'error': str(e)}
