"""Configuration loader for ARCHER"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv


class ConfigLoader:
    """Loads configuration from .env and YAML files"""
    
    def __init__(self, base_dir: str = None):
        """
        Initialize configuration loader
        
        Args:
            base_dir: Base directory for ARCHER (defaults to project root)
        """
        if base_dir is None:
            # Default to parent of src directory
            base_dir = Path(__file__).parent.parent.parent
        
        self.base_dir = Path(base_dir)
        self.config: Dict[str, Any] = {}
        
        # Load environment variables
        env_file = self.base_dir / ".env"
        if env_file.exists():
            load_dotenv(env_file)
            print(f"✓ Loaded environment from {env_file}")
        else:
            print(f"ℹ No .env file found (looked in {env_file})")
    
    def load_settings(self, settings_path: str = None) -> Dict[str, Any]:
        """
        Load settings from YAML file
        
        Args:
            settings_path: Path to settings.yaml (defaults to config/settings.yaml)
            
        Returns:
            Settings dictionary
        """
        if settings_path is None:
            settings_path = self.base_dir / "config" / "settings.yaml"
        else:
            settings_path = Path(settings_path)
        
        if not settings_path.exists():
            print(f"ℹ No settings file found at {settings_path}, using defaults")
            defaults = self._default_settings()
            self.config.update(defaults)
            return defaults
        
        with open(settings_path, 'r', encoding='utf-8') as f:
            settings = yaml.safe_load(f)
        
        print(f"✓ Loaded settings from {settings_path}")
        self.config.update(settings)
        return settings
    
    def _default_settings(self) -> Dict[str, Any]:
        """Default settings when no settings.yaml exists"""
        return {
            "system": {
                "log_level": os.getenv("LOG_LEVEL", "INFO"),
                "environment": os.getenv("ARCHER_ENV", "development")
            },
            "database": {
                "path": os.getenv("DB_PATH", "data/sqlite/archer.db")
            },
            "llm": {
                "primary_model": os.getenv("OLLAMA_MODEL", "llama3.2:3b-instruct"),
                "embed_model": os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text"),
                "ollama_host": os.getenv("OLLAMA_HOST", "http://localhost:11434")
            },
            "vector_db": {
                "chromadb_host": os.getenv("CHROMADB_HOST", "http://localhost:8000"),
                "chromadb_auth_token": os.getenv("CHROMA_AUTH_TOKEN", "default_token")
            },
            "graph_db": {
                "neo4j_uri": os.getenv("NEO4J_URI", "bolt://localhost:7687"),
                "neo4j_password": os.getenv("NEO4J_PASSWORD", "archer_password")
            },
            "redis": {
                "host": os.getenv("REDIS_HOST", "localhost"),
                "port": int(os.getenv("REDIS_PORT", "6379"))
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value
        
        Args:
            key: Dot-separated key path (e.g., "system.log_level")
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def get_all(self) -> Dict[str, Any]:
        """Get all configuration"""
        return self.config


# Singleton instance
_config_instance: ConfigLoader = None


def get_config(base_dir: str = None) -> ConfigLoader:
    """
    Get or create configuration singleton
    
    Args:
        base_dir: Base directory for ARCHER
        
    Returns:
        ConfigLoader instance
    """
    global _config_instance
    
    if _config_instance is None:
        _config_instance = ConfigLoader(base_dir)
        _config_instance.load_settings()
    
    return _config_instance
