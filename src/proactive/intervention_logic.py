"""
Intervention Logic module.
Decides if and how to intervene based on concerns.
"""

from typing import Dict, Any, Tuple, Optional
import logging
from datetime import datetime

class InterventionLogic:
    """
    Decides on interventions.
    """
    
    def __init__(self):
        self.logger = logging.getLogger("InterventionLogic")
        # In a real system, we'd track cooldowns here or in DB
        
    def should_intervene(self, concern: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """
        Evaluate concern and decide strategy.
        Returns: (should_intervene, intervention_plan)
        """
        ctype = concern.get("concern_type")
        severity = concern.get("severity", 0)
        
        # Simple Logic: Intervene if severity > 0.6
        if severity > 0.6:
            # Generate intervention plan
            plan = {
                "intervention_type": "suggestion",
                "message": concern.get("description"),
                "action_items": ["Take a short walk", "Drink water"],
                "channel": "voice_or_screen",
                "timestamp": datetime.now().isoformat()
            }
            return True, plan
            
        return False, None
