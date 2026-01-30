"""
Memory Manager for ARCHER
Coordinating the 4-tier memory system.
"""

from typing import Dict, Any, List, Optional
import logging

from .tier1_working import WorkingMemory
from .tier2_episodic import EpisodicMemory
from .tier3_semantic import SemanticMemory
from .tier4_consolidation import ConsolidationEngine
from .embedding_service import EmbeddingService

class MemoryManager:
    """
    Central facade for the Memory System.
    
    Provides a unified API for:
    - Adding context/memories (Tier 1 & 2)
    - Retrieving relevant context (Tier 2 & 3)
    - Managing user facts (Tier 3)
    """
    
    def __init__(self, db_path: str = "data/sqlite/archer.db"):
        self.logger = logging.getLogger("MemoryManager")
        self.db_path = db_path
        
        # Initialize Services
        self.embedding_service = EmbeddingService()
        
        # Initialize Tiers
        self.working = WorkingMemory()
        self.episodic = EpisodicMemory(self.embedding_service)
        self.semantic = SemanticMemory()
        self.consolidation = ConsolidationEngine()
        
        self.logger.info("Memory Manager initialized with Tiers 1-4")

    async def add_context(self, content: str, source: str, metadata: Dict[str, Any] = None):
        """
        Add new context.
        1. Adds to Working Memory (Tier 1)
        2. Adds to Episodic Memory (Tier 2) if significant
        """
        if metadata is None:
            metadata = {}
        metadata["source"] = source
        
        # Tier 1: Add to working memory buffer
        self.working.add({"content": content, "metadata": metadata})
        
        # Tier 2: Persist to episodic memory
        self.episodic.add_memory(content, metadata)
        
        self.logger.info(f"Context added from {source}")

    async def get_relevant_context(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Retrieve relevant context.
        Combines Working Memory (recent) + Episodic (search).
        """
        # 1. Get recent context from Working Memory
        recent = self.working.get_context()
        
        # 2. Search Episodic Memory
        historical = self.episodic.search(query, limit)
        
        return {
            "recent": recent,
            "historical": historical
        }

    def get_fact(self, key: str) -> Optional[Any]:
        """Wrapper for Semantic Memory"""
        return self.semantic.get_fact(key)

    def set_fact(self, category: str, key: str, value: Any):
        """Wrapper for Semantic Memory"""
        self.semantic.add_fact(category, key, value)

    async def consolidate(self):
        """Trigger consolidation cycle"""
        await self.consolidation.run_nightly_cycle()

