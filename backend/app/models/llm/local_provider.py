from typing import List, Optional
import os
import logging
from sentence_transformers import SentenceTransformer
from .base import LLMProvider, ModelConfig

class LocalProvider(LLMProvider):
    """Local implementation of LLM provider using sentence-transformers."""
    
    def __init__(self):
        """Initialize local models."""
        self.logger = logging.getLogger(__name__)
        self.logger.info("Initializing local embedding model")
        
        # Use a consistent embedding model
        try:
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            self.logger.info("Successfully loaded local embedding model")
        except Exception as e:
            self.logger.error(f"Error loading embedding model: {str(e)}")
            raise

    def generate_summary(self, text: str, team_context: Optional[str] = None) -> str:
        """Generate a summary (not implemented for local provider)."""
        return "Summary generation not available with local provider. Please use OpenAI or Mistral."

    def generate_response(self, query: str, context: List[str]) -> str:
        """Generate a response (not implemented for local provider)."""
        return "Response generation not available with local provider. Please use OpenAI or Mistral."

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using sentence-transformers."""
        try:
            self.logger.info(f"Generating embeddings for {len(texts)} texts using local model")
            embeddings = self.embedding_model.encode(texts)
            self.logger.info(f"Generated embeddings with dimension {len(embeddings[0])}")
            return embeddings.tolist()
            
        except Exception as e:
            self.logger.error(f"Error generating embeddings with local model: {str(e)}")
            raise Exception(f"Error generating embeddings with local model: {str(e)}")
