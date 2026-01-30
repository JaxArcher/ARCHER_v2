"""
ARCHER Integration Framework
Connects the system to external services (APIs, Local Apps, MCP).
"""

from .base import BaseIntegration
from .manager import IntegrationManager

__all__ = ["BaseIntegration", "IntegrationManager"]
