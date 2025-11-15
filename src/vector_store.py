from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from typing import List, Dict
import os


class VectorStore:
    """Handles Qdrant vector database operations"""
    
    def __init__(self, collection_name: str = "trace_documents"):
        self.collection_name = collection_name
        self.storage_path = os.path.join(os.getcwd(), "qdrant_storage")
        
        # Initialize Qdrant client with local storage
        self.client = QdrantClient(path=self.storage_path)
        
        print(f"Qdrant initialized with local storage at: {self.storage_path}")
    
    def create_collection(self, vector_size: int = 512):
        """Create a new collection"""
        try:
            # Check if collection exists
            collections = self.client.get_collections().collections
            if any(col.name == self.collection_name for col in collections):
                print(f"Collection '{self.collection_name}' already exists")
                return
            
            # Create collection
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=Distance.COSINE
                )
            )
            print(f"Collection '{self.collection_name}' created successfully")
        except Exception as e:
            print(f"Error creating collection: {e}")
            raise
    
    def insert_documents(self, chunks: List[Dict], embeddings: List[List[float]]):
        """Insert documents with their embeddings"""
        try:
            points = []
            for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                point = PointStruct(
                    id=idx,
                    vector=embedding,
                    payload={
                        'text': chunk['text'],
                        'chunk_id': chunk['id'],
                        'tokens': chunk['tokens'],
                        'chunk_index': chunk['chunk_index']
                    }
                )
                points.append(point)
            
            # Insert in batches
            batch_size = 100
            for i in range(0, len(points), batch_size):
                batch = points[i:i + batch_size]
                self.client.upsert(
                    collection_name=self.collection_name,
                    points=batch
                )
                print(f"Inserted batch {i // batch_size + 1}/{(len(points) - 1) // batch_size + 1}")
            
            print(f"Successfully inserted {len(points)} documents")
        except Exception as e:
            print(f"Error inserting documents: {e}")
            raise
    
    def search(self, query_vector: List[float], top_k: int = 5, score_threshold: float = 0.7):
        """Search for similar documents"""
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=top_k,
                score_threshold=score_threshold
            )
            return results
        except Exception as e:
            print(f"Error searching: {e}")
            raise
    
    def get_collection_info(self):
        """Get collection statistics"""
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                'vectors_count': info.vectors_count,
                'points_count': info.points_count,
                'status': info.status
            }
        except Exception as e:
            print(f"Error getting collection info: {e}")
            return None
    
    def is_initialized(self) -> bool:
        """Check if collection is initialized and has documents"""
        try:
            collections = self.client.get_collections().collections
            if not any(col.name == self.collection_name for col in collections):
                return False
            
            info = self.get_collection_info()
            return info and info['points_count'] > 0
        except:
            return False
    
    def delete_collection(self):
        """Delete the collection"""
        try:
            self.client.delete_collection(self.collection_name)
            print(f"Collection '{self.collection_name}' deleted")
        except Exception as e:
            print(f"Error deleting collection: {e}")
