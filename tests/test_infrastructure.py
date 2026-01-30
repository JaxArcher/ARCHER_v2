"""Test basic infrastructure components"""

import pytest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.database import Database
from src.core.config_loader import ConfigLoader
from src.agents.agent_loader import AgentLoader


def test_database_connection():
    """Test database connection and schema initialization"""
    db = Database(":memory:")  # In-memory database for testing
    
    # Test connection
    assert db.conn is not None
    
    # Test basic query
    result = db.fetchone("SELECT 1 as test")
    assert result["test"] == 1
    
    db.close()


def test_config_loader():
    """Test configuration loader"""
    config = ConfigLoader()
    
    # Test default settings
    settings = config._default_settings()
    assert "system" in settings
    assert "database" in settings
    
    # Test get method
    log_level = config.get("system.log_level", "INFO")
    assert log_level is not None


def test_agent_loader():
    """Test agent configuration loader"""
    # Create test agent config
    config_dir = Path("config/agents")
    
    if config_dir.exists():
        loader = AgentLoader(config_dir)
        
        # Try to load assistant agent
        try:
            agent = loader.load_agent("assistant")
            assert agent.name == "assistant"
            assert agent.llm is not None
            print(f"✓ Loaded agent: {agent.display_name}")
        except FileNotFoundError:
            pytest.skip("Assistant agent config not found")


if __name__ == "__main__":
    print("Running ARCHER infrastructure tests...")
    print("=" * 50)
    
    print("\n[1/3] Testing database...")
    test_database_connection()
    print("✓ Database test passed")
    
    print("\n[2/3] Testing config loader...")
    test_config_loader()
    print("✓ Config loader test passed")
    
    print("\n[3/3] Testing agent loader...")
    test_agent_loader()
    print("✓ Agent loader test passed")
    
    print("\n" + "=" * 50)
    print("✅ All tests passed!")
