"""Agent configuration loader"""

import yaml
from pathlib import Path
from typing import Dict
from .agent_config import AgentConfig, LLMConfig, InterventionConfig, VoiceConfig


class AgentLoader:
    """Loads agent configurations from YAML files"""
    
    def __init__(self, config_dir: Path):
        """
        Initialize agent loader
        
        Args:
            config_dir: Directory containing agent YAML configs
        """
        self.config_dir = Path(config_dir)
        self.prompts_dir = self.config_dir.parent / "prompts"
    
    def load_agent(self, agent_name: str) -> AgentConfig:
        """
        Load single agent configuration
        
        Args:
            agent_name: Name of agent to load
            
        Returns:
            Parsed AgentConfig object
        """
        # Read YAML config
        config_path = self.config_dir / f"{agent_name}.yaml"
        
        if not config_path.exists():
            raise FileNotFoundError(f"Agent config not found: {config_path}")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)
        
        agent_data = config_data['agent']
        
        # Load system prompt from file
        if 'system_prompt_file' in agent_data:
            prompt_file = self.prompts_dir / agent_data['system_prompt_file']
            if prompt_file.exists():
                with open(prompt_file, 'r', encoding='utf-8') as f:
                    agent_data['system_prompt'] = f.read()
            else:
                agent_data['system_prompt'] = f"You are {agent_data['display_name']}."
        
        # Parse nested configs
        agent_data['llm'] = LLMConfig(**agent_data.get('llm', {}))
        
        if 'intervention' in agent_data:
            agent_data['intervention'] = InterventionConfig(**agent_data['intervention'])
        
        if 'voice' in agent_data:
            agent_data['voice'] = VoiceConfig(**agent_data['voice'])
        
        # Create agent config
        agent_config = AgentConfig(**agent_data)
        
        print(f"✓ Loaded agent: {agent_config.display_name} ({agent_config.name})")
        
        return agent_config
    
    def load_all_agents(self) -> Dict[str, AgentConfig]:
        """
        Load all agent configurations from directory
        
        Returns:
            Dictionary mapping agent name to AgentConfig
        """
        agents = {}
        
        # Find all YAML files in config directory
        for config_file in self.config_dir.glob("*.yaml"):
            agent_name = config_file.stem
            try:
                agents[agent_name] = self.load_agent(agent_name)
            except Exception as e:
                print(f"✗ Failed to load agent {agent_name}: {e}")
        
        print(f"✓ Loaded {len(agents)} agent(s)")
        
        return agents
