"""
Tier 1: Working Memory
Manages current context window and session state.
"""

from typing import List, Dict, Any, Optional
from collections import deque

class WorkingMemory:
    """
    Manages short-term working memory.
    """
    
    def __init__(self, max_items: int = 10):
        # Rolling buffer for recent interactions
        self.buffer = deque(maxlen=max_items)
        self.session_data = {}

    def add(self, item: Dict[str, Any]):
        """Add item to working memory"""
        self.buffer.append(item)
        
    def get_context(self) -> List[Dict[str, Any]]:
        """Get current context buffer"""
        return list(self.buffer)
        
    def clear(self):
        """Clear working memory"""
        self.buffer.clear()
        self.session_data.clear()
