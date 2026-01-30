"""
Tool Registry.
Central directory for all available tools.
"""

import logging
from typing import Dict, List, Optional, Any
from .base import Tool

class ToolRegistry:
    """
    Singleton registry for tools.
    """
    
    def __init__(self):
        self.logger = logging.getLogger("ToolRegistry")
        self._tools: Dict[str, Tool] = {}
        
    def register(self, tool: Tool):
        """Register a new tool"""
        if tool.name in self._tools:
            self.logger.warning(f"Overwriting tool: {tool.name}")
            
        self._tools[tool.name] = tool
        self.logger.debug(f"Registered tool: {tool.name}")

    def get_tool(self, name: str) -> Optional[Tool]:
        """Get tool by name"""
        return self._tools.get(name)

    def list_tools(self, category: str = None) -> List[Tool]:
        """List tools, optionally filtered by category"""
        if category:
            return [t for t in self._tools.values() if t.category == category]
        return list(self._tools.values())
        
    def get_all_tools(self) -> Dict[str, Tool]:
        return self._tools

# Singleton pattern
_registry_instance = None

def get_tool_registry() -> ToolRegistry:
    global _registry_instance
    if _registry_instance is None:
        _registry_instance = ToolRegistry()
    return _registry_instance
