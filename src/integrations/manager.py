"""
Integration Manager.
Manages the lifecycle of external integrations.
"""

import asyncio
import logging
from typing import Dict, Optional, Any
from .base import BaseIntegration

class IntegrationManager:
    """
    Singleton manager for integrations.
    """
    
    def __init__(self):
        self.logger = logging.getLogger("IntegrationManager")
        self._integrations: Dict[str, BaseIntegration] = {}
        
    def register(self, integration: BaseIntegration):
        """Register a new integration"""
        self._integrations[integration.name] = integration
        self.logger.info(f"Registered integration: {integration.name}")
        
    def get_integration(self, name: str) -> Optional[BaseIntegration]:
        """Get integration by name"""
        return self._integrations.get(name)
        
    async def start_all(self):
        """Connect all registered integrations"""
        self.logger.info("Starting all integrations...")
        for name, integration in self._integrations.items():
            try:
                success = await integration.connect()
                if success:
                    self.logger.info(f"✓ Connected to {name}")
                else:
                    self.logger.error(f"✗ Failed to connect to {name}")
            except Exception as e:
                self.logger.error(f"Error connecting to {name}: {e}")
                
    async def stop_all(self):
        """Disconnect all integrations"""
        self.logger.info("Stopping all integrations...")
        for name, integration in self._integrations.items():
            try:
                await integration.disconnect()
            except Exception as e:
                self.logger.error(f"Error disconnecting {name}: {e}")
                
    def get_all_status(self) -> Dict[str, Any]:
        """Get status of all integrations"""
        return {name: i.get_status() for name, i in self._integrations.items()}

# Singleton
_integration_manager = None

def get_integration_manager() -> IntegrationManager:
    global _integration_manager
    if _integration_manager is None:
        _integration_manager = IntegrationManager()
    return _integration_manager
