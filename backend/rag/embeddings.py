from sentence_transformers import SentenceTransformer
from typing import List
import numpy as np


class EmbeddingGenerator:
    # Handles text embedding generation using sentence transformers
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize embedding model
        Using all-MiniLM-L6-v2 - good balance of performance and quality for FAQ retrieval
        """
        self.model = SentenceTransformer(model_name)
        self.model_name = model_name
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        # Generate embeddings for a list of texts
        embeddings = self.model.encode(texts, convert_to_tensor=False)
        return embeddings
    
    def generate_single_embedding(self, text: str) -> np.ndarray:
        # Generate embedding for a single text
        embedding = self.model.encode([text], convert_to_tensor=False)
        return embedding[0]


# Global embedding generator instance - lazy loaded
_embedding_generator = None


def get_embedding_generator() -> EmbeddingGenerator:
    # Get the global embedding generator instance (lazy loaded)
    global _embedding_generator
    if _embedding_generator is None:
        _embedding_generator = EmbeddingGenerator()
    return _embedding_generator