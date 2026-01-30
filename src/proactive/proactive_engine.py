"""
Proactive Engine.
The "Subconscious" that listens to events and triggers interventions.
"""

import asyncio
import logging
from typing import Dict, Any

from src.core.event_bus import get_event_bus
from .pattern_engine import PatternDetector
from .concern_analyzer import ConcernAnalyzer
from .intervention_logic import InterventionLogic

class ProactiveEngine:
    """
    Main coordinator for proactive behavior.
    """
    
    def __init__(self):
        self.logger = logging.getLogger("ProactiveEngine")
        self.event_bus = get_event_bus()
        
        # Components
        self.pattern_detector = PatternDetector()
        self.concern_analyzer = ConcernAnalyzer()
        self.intervention_logic = InterventionLogic()
        
        self.running = False
        
    async def start(self):
        """Start listening to observations"""
        if self.running:
            return
            
        self.running = True
        self.logger.info("Starting Proactive Engine...")
        
        # Subscribe to all observations
        self.event_bus.subscribe("observation.tier0", self._handle_observation)
        self.event_bus.subscribe("observation.tier1", self._handle_observation)
        
    async def stop(self):
        """Stop engine"""
        self.running = False
        self.logger.info("Stopping Proactive Engine...")
        
    async def _handle_observation(self, event_type: str, data: Dict[str, Any]):
        """
        Pipeline: Observation -> Pattern -> Concern -> Intervention
        """
        if not self.running:
            return

        # 1. Detect Patterns
        patterns = self.pattern_detector.detect(data)
        
        for pattern in patterns:
            self.logger.debug(f"Pattern detected: {pattern['pattern_type']}")
            
            # 2. Analyze Concerns
            concern = self.concern_analyzer.analyze(pattern)
            
            if concern:
                self.logger.info(f"Concern identified: {concern['concern_type']}")
                
                # 3. Decide Intervention
                should_act, plan = self.intervention_logic.should_intervene(concern)
                
                if should_act and plan:
                    self.logger.info(f"Triggering intervention: {plan['message']}")
                    
                    # Publish Intervention Request
                    await self.event_bus.publish(
                        event_type="intervention.new",
                        source="proactive_engine",
                        severity=concern["severity"],
                        metadata=plan
                    )
