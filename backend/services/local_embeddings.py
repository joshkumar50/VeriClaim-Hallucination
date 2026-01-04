"""
Local embeddings using Sentence Transformers.
Provides fast, free, deterministic embeddings without API calls.
"""
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Union

class LocalEmbeddings:
    """Local embedding generator using Sentence Transformers"""
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize local embeddings model.
        
        Args:
            model_name: HuggingFace model name for embeddings
        """
        print(f"[INFO] Loading local embeddings model: {model_name}")
        try:
            self.model = SentenceTransformer(model_name)
            self.available = True
            print(f"[SUCCESS] Local embeddings ready!")
        except Exception as e:
            print(f"[ERROR] Failed to load embeddings: {e}")
            self.available = False
            self.model = None
    
    def embed(self, texts: Union[str, List[str]]) -> np.ndarray:
        """
        Generate embeddings for text(s).
        
        Args:
            texts: Single text string or list of texts
            
        Returns:
            numpy array of embeddings
        """
        if not self.available:
            raise Exception("Local embeddings not available")
        
        # Convert single string to list
        if isinstance(texts, str):
            texts = [texts]
        
        # Generate embeddings
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings
    
    def embed_content(self, content: Union[str, List[str]], task_type: str = "semantic_similarity") -> dict:
        """
        Compatibility wrapper matching Gemini API format.
        
        Args:
            content: Text or list of texts to embed
            task_type: Ignored (for compatibility)
            
        Returns:
            Dict with 'embedding' key containing list of embeddings
        """
        embeddings = self.embed(content)
        
        # Convert to list format matching Gemini API
        if len(embeddings.shape) == 1:
            # Single embedding
            embedding_list = [embeddings.tolist()]
        else:
            # Multiple embeddings
            embedding_list = [emb.tolist() for emb in embeddings]
        
        return {"embedding": embedding_list}

# Global instance
_embedder_instance = None

def get_embedder(model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> LocalEmbeddings:
    """Get or create global embedder instance"""
    global _embedder_instance
    if _embedder_instance is None:
        _embedder_instance = LocalEmbeddings(model_name)
    return _embedder_instance

def embed_content(model: str, content: Union[str, List[str]], task_type: str = "semantic_similarity") -> dict:
    """
    Global function matching Gemini API signature.
    
    Args:
        model: Ignored (uses local model)
        content: Text to embed
        task_type: Ignored
        
    Returns:
        Dict with embeddings
    """
    embedder = get_embedder()
    return embedder.embed_content(content, task_type)
