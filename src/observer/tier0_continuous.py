"""
Tier 0: Continuous Monitoring Loop
Runs every 30 seconds to capture basic activity metrics.
"""

import asyncio
import logging
import json
from datetime import datetime
from typing import Dict, Any

from src.core.event_bus import get_event_bus

class Tier0Loop:
    """
    Lightweight loop for presence and activity detection.
    """
    
    def __init__(self):
        self.logger = logging.getLogger("Tier0Loop")
        self.event_bus = get_event_bus()
    
    async def scan(self) -> Dict[str, Any]:
        """
        Perform a quick scan of user activity.
        In Phase 3, this will check mouse/keyboard stats.
        For now, we mock valid data.
        """
        # Mock activity data
        data = {
            "timestamp": datetime.now().isoformat(),
            "user_active": True,
            "active_window": "VS Code",
            "mouse_movement": 120, # pixels
            "keystrokes": 45
        }
        
        # Publish event
        await self.event_bus.publish(
            event_type="observation.tier0",
            source="observer.tier0",
            severity=0.0,
            metadata=data
        )
        
        self.logger.debug("Tier 0 Scan Complete")
        return data
