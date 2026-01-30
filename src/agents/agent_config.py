"""Agent configuration data models"""

from pydantic import BaseModel, Field
from typing import List, Optional


class LLMConfig(BaseModel):
    """LLM configuration for an agent"""
    model: str = "llama3.2:3b-instruct"
    temperature: float = Field(0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(500, gt=0)
    top_p: float = Field(0.9, ge=0.0, le=1.0)


class InterventionConfig(BaseModel):
    """Intervention configuration for an agent"""
    enabled: bool = True
    severity_threshold: float = Field(0.6, ge=0.0, le=1.0)
    cooldown_minutes: int = Field(30, gt=0)
    max_per_day: int = Field(5, gt=0)


class VoiceConfig(BaseModel):
    """Voice configuration for an agent"""
    enabled: bool = True
    tts_voice: str = "default"
    speaking_rate: float = Field(1.0, gt=0.0, le=2.0)
    pitch: float = Field(1.0, gt=0.0, le=2.0)


class AgentConfig(BaseModel):
    """Complete agent configuration"""
    name: str
    display_name: str
    description: str
    llm: LLMConfig
    system_prompt: str = ""  # Loaded from file
    system_prompt_file: str = ""  # Path to prompt file
    tools: List[str] = []
    memory_access: List[str] = ["tier1_working"]
    intervention: Optional[InterventionConfig] = None
    voice: Optional[VoiceConfig] = None
    settings: dict = {}
    
    class Config:
        extra = "allow"  # Allow additional fields
