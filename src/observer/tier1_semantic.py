"""
Tier 1: Semantic Monitoring Loop
Runs every 5 minutes to perform deep analysis (Vision/Audio).
"""

import asyncio
import logging
import json
from datetime import datetime
from typing import Dict, Any

from src.core.event_bus import get_event_bus
from src.memory.memory_manager import MemoryManager

class Tier1Loop:
    """
    Semantic loop for understanding context.
    """
    
    def __init__(self, memory_manager: MemoryManager = None):
        self.logger = logging.getLogger("Tier1Loop")
        self.event_bus = get_event_bus()
        self.memory_manager = memory_manager
    
    async def analyze(self) -> Dict[str, Any]:
        """
        Perform semantic analysis.
        In Phase 3, this will send images to Vision LLM.
        For now, we mock the output of that analysis.
        """
        self.logger.info("Starting Semantic Analysis...")
        
        # Mock semantic data from Vision LLM
        analysis_result = {
            "timestamp": datetime.now().isoformat(),
            "user_state": "focused",
            "activity_type": "coding",
            "screen_content": "VS Code - Python implementation",
            "environment": "home_office",
            "posture": "upright"
        }
        
        # 1. Publish Event
        await self.event_bus.publish(
            event_type="observation.tier1",
            source="observer.tier1",
            severity=0.1,
            metadata=analysis_result
        )
        
        # 2. Add to Memory (if manager provided)
        if self.memory_manager:
            await self.memory_manager.add_context(
                content=f"User is {analysis_result['activity_type']} in {analysis_result['environment']}.",
                source="observer.tier1",
                metadata=analysis_result
            )
            
        self.logger.info("Tier 1 Analysis Complete")
        return analysis_result
