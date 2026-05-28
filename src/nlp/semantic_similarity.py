"""Semantic similarity calculation."""

from typing import List
import numpy as np
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

try:
    from sentence_transformers import SentenceTransformer
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logger.warning("sentence_transformers not available")


class SemanticSimilarityCalculator:
    """Calculate semantic similarity between texts."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize semantic similarity calculator.
        
        Args:
            model_name: Name of SentenceTransformer model
        """
        self.model = None
        self.model_name = model_name
        
        if TRANSFORMERS_AVAILABLE:
            try:
                self.model = SentenceTransformer(model_name)
                logger.info(f"Loaded SentenceTransformer model: {model_name}")
            except Exception as e:
                logger.error(f"Failed to load model {model_name}: {e}")
        else:
            logger.warning("SentenceTransformer not available")
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate cosine similarity between two texts.
        
        Args:
            text1: First text
            text2: Second text
            
        Returns:
            Similarity score (0-1)
        """
        if self.model is None:
            logger.warning("Model not available, returning 0.0")
            return 0.0
        
        try:
            embeddings = self.model.encode([text1, text2])
            
            # Calculate cosine similarity
            sim = np.dot(embeddings[0], embeddings[1]) / (
                np.linalg.norm(embeddings[0]) * np.linalg.norm(embeddings[1])
            )
            
            return float(np.clip(sim, 0, 1))
        
        except Exception as e:
            logger.error(f"Error calculating similarity: {e}")
            return 0.0
    
    def calculate_batch_similarity(
        self, 
        texts1: List[str], 
        texts2: List[str]
    ) -> List[float]:
        """
        Calculate similarity for multiple pairs.
        
        Args:
            texts1: List of first texts
            texts2: List of second texts
            
        Returns:
            List of similarity scores
        """
        if self.model is None:
            return [0.0] * len(texts1)
        
        try:
            embeddings1 = self.model.encode(texts1)
            embeddings2 = self.model.encode(texts2)
            
            similarities = []
            for e1, e2 in zip(embeddings1, embeddings2):
                sim = np.dot(e1, e2) / (np.linalg.norm(e1) * np.linalg.norm(e2))
                similarities.append(float(np.clip(sim, 0, 1)))
            
            return similarities
        
        except Exception as e:
            logger.error(f"Error calculating batch similarity: {e}")
            return [0.0] * len(texts1)
