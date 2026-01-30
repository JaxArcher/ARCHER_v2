"""
Event Bus for ARCHER System
Handles event publication, subscription, and persistence.
"""

import asyncio
import json
import logging
from typing import Dict, List, Callable, Any, Optional
from datetime import datetime

from .database import get_database

class EventBus:
    """
    Central event bus for ARCHER.
    
    Features:
    - Async event publishing
    - Topic-based subscription (event_type)
    - Persistence to SQLite 'events' table
    - Error handling for subscribers
    """
    
    def __init__(self):
        self.subscribers: Dict[str, List[Callable]] = {}
        self.logger = logging.getLogger("EventBus")
        
    def subscribe(self, event_type: str, callback: Callable):
        """
        Subscribe to an event type.
        
        Args:
            event_type: Event type string (e.g., 'observation.camera')
            callback: Async function to call when event occurs
        """
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(callback)
        self.logger.debug(f"Subscribed to {event_type}")

    async def publish(self, event_type: str, source: str, severity: float = 0.0, metadata: Dict = None):
        """
        Publish an event.
        
        Args:
            event_type: Type of event
            source: Source component (e.g., 'observer', 'orchestrator')
            severity: 0.0 to 1.0
            metadata: Additional data dict
        """
        if metadata is None:
            metadata = {}
            
        # 1. Persist to Database
        try:
            db = get_database()
            if db:
                metadata_json = json.dumps(metadata)
                db.execute(
                    """
                    INSERT INTO events (event_type, source, severity, metadata, processed)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (event_type, source, severity, metadata_json, False)
                )
        except Exception as e:
            self.logger.error(f"Failed to persist event {event_type}: {e}")
            
        # 2. Notify Subscribers
        if event_type in self.subscribers:
            tasks = []
            for callback in self.subscribers[event_type]:
                # Wrap callback in task to run concurrently
                tasks.append(asyncio.create_task(self._safe_execute(callback, event_type, metadata)))
            
            # Optionally wait for all, or fire and forget
            # For now, fire and forget but log errors (handled in _safe_execute)
            
    async def _safe_execute(self, callback: Callable, event_type: str, data: Any):
        """Execute callback safely"""
        try:
            await callback(event_type, data)
        except Exception as e:
            self.logger.error(f"Error in subscriber for {event_type}: {e}")

# Singleton instance
_event_bus_instance: Optional[EventBus] = None

def get_event_bus() -> EventBus:
    """Get singleton EventBus instance"""
    global _event_bus_instance
    if _event_bus_instance is None:
        _event_bus_instance = EventBus()
    return _event_bus_instance
