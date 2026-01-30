"""
Embedding Service
Generates vector embeddings for text using Ollama.
"""

import logging
from typing import List
from langchain_ollama import OllamaEmbeddings
from src.core.config_loader import get_config

class EmbeddingService:
    """
    Wrapper for embedding generation.
    Uses Ollama by default.
    """
    
    def __init__(self, model: str = None, base_url: str = None):
        self.logger = logging.getLogger("EmbeddingService")
        config = get_config()
        
        self.model = model or config.get("llm.embed_model") or "nomic-embed-text"
        self.base_url = base_url or config.get("llm.ollama_host")
        
        try:
            self._client = OllamaEmbeddings(
                model=self.model,
                base_url=self.base_url
            )
            self.logger.info(f"Embedding Service initialized with model: {model}")
        except Exception as e:
            self.logger.error(f"Failed to initialize embedding service: {e}")
            self._client = None

    def embed_query(self, text: str) -> List[float]:
        """Embed a single query string"""
        if not self._client:
            return []
        try:
            return self._client.embed_query(text)
        except Exception as e:
            self.logger.error(f"Error embedding query: {e}")
            return []

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of documents"""
        if not self._client:
            return []
        try:
            return self._client.embed_documents(texts)
        except Exception as e:
            self.logger.error(f"Error embedding documents: {e}")
            return []
