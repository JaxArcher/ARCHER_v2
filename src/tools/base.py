"""
Base Tool Definition.
Use Pydantic for validation and easy schema generation.
"""

from typing import Callable, List, Dict, Any, Optional
from pydantic import BaseModel, Field

class Tool(BaseModel):
    """
    Standard definition for an ARCHER tool.
    """
    name: str
    category: str
    description: str
    parameters: Dict[str, Any] # JSON Schema for args
    execute: Callable = Field(exclude=True) # The actual function
    requires_confirmation: bool = False
    safety_level: int = 0 # 0=Safe, 1=Cautious, 2=Risky
    agent_permissions: List[str] = Field(default_factory=lambda: ["all"])

    class Config:
        arbitrary_types_allowed = True
