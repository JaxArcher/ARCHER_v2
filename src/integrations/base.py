"""
Base Integration Definition.
Standardizes how ARCHER connects to external services.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging

class BaseIntegration(ABC):
    """
    Abstract base class for all external integrations.
    """
    
    def __init__(self, name: str, config: Dict[str, Any]):
        self.name = name
        self.config = config
        self.logger = logging.getLogger(f"Integration.{name}")
        self._connected = False
        
    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection to the service."""
        pass
        
    @abstractmethod
    async def disconnect(self):
        """Disconnect from the service."""
        pass
        
    @abstractmethod
    async def check_health(self) -> bool:
        """Check if connection is healthy."""
        pass
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status."""
        return {
            "name": self.name,
            "connected": self._connected,
            "type": self.__class__.__name__
        }
