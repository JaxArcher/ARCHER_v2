"""
Tier 2: Episodic Memory
Stores conversation history and events in ChromaDB.
"""

import logging
import uuid
import chromadb
from typing import List, Dict, Any, Optional
from datetime import datetime

from .embedding_service import EmbeddingService
from src.core.config_loader import get_config

class EpisodicMemory:
    """
    Manages episodic memory using ChromaDB.
    """
    
    def __init__(self, embedding_service: EmbeddingService, host: str = None):
        self.logger = logging.getLogger("EpisodicMemory")
        self.embedding_service = embedding_service
        
        config = get_config()
        host = host or config.get("vector_db.chromadb_host")
        
        try:
            # Parse host string to extract host and port safely
            # host string might be "http://localhost:8010"
            if "://" in host:
                scheme_rest = host.split("://")
                rest = scheme_rest[1]
                if ":" in rest:
                    h, p = rest.split(":")
                    self.client = chromadb.HttpClient(host=h, port=int(p))
                else:
                    self.client = chromadb.HttpClient(host=rest, port=8000)
            else:
                 self.client = chromadb.HttpClient(host=host, port=8000)
            self.collection = self.client.get_or_create_collection(name="episodic_memory")
            self.logger.info("Episodic Memory initialized (ChromaDB)")
        except Exception as e:
            self.logger.error(f"Failed to connect to ChromaDB: {e}")
            self.client = None
            self.collection = None

    def add_memory(self, text: str, metadata: Dict[str, Any] = None):
        """
        Add a memory trace.
        """
        if not self.collection:
            return

        if metadata is None:
            metadata = {}
            
        # Add timestamp if not present
        if "timestamp" not in metadata:
            metadata["timestamp"] = datetime.now().isoformat()

        # Generate embedding
        embedding = self.embedding_service.embed_query(text)
        if not embedding:
            return

        try:
            self.collection.add(
                documents=[text],
                embeddings=[embedding],
                metadatas=[metadata],
                ids=[str(uuid.uuid4())]
            )
            self.logger.debug(f"Added memory: {text[:30]}...")
        except Exception as e:
            self.logger.error(f"Error adding memory: {e}")

    def search(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Semantic search for memories.
        """
        if not self.collection:
            return []

        embedding = self.embedding_service.embed_query(query)
        if not embedding:
            return []

        try:
            results = self.collection.query(
                query_embeddings=[embedding],
                n_results=limit
            )
            
            # Format results
            memories = []
            if results["documents"]:
                for i, doc in enumerate(results["documents"][0]):
                    memories.append({
                        "content": doc,
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                        "distance": results["distances"][0][i] if results["distances"] else 0.0
                    })
            return memories
            
        except Exception as e:
            self.logger.error(f"Error searching memory: {e}")
            return []
