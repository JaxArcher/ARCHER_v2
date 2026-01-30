"""
Test script for ARCHER Integration Framework.
Verifies Manager, Base Class, and Google Integration.
"""

import asyncio
import sys
import logging
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.integrations.manager import get_integration_manager
from src.integrations.google_workspace import GoogleWorkspaceIntegration
from src.integrations.home_assistant import HomeAssistantIntegration
from src.integrations.mcp_client import MCPClientIntegration

# Configure Logging
logging.basicConfig(level=logging.INFO)

async def test_integration_Framework():
    print("\n[Testing Integration Framework]")
    
    mgr = get_integration_manager()
    
    # 1. Register Integration
    config = {"api_key": "DEBUG_KEY"}
    google_int = GoogleWorkspaceIntegration(config)
    mgr.register(google_int)
    
    print("  ✓ Registered Google Workspace")
    
    # 2. Start All
    await mgr.start_all()
    
    # Verify Connection
    status = mgr.get_all_status()
    assert status["google_workspace"]["connected"] is True
    print("  ✓ Connected successfully")
    
    # 3. Use Integration
    result = await google_int.create_event("Team Meeting", "10:00")
    assert "[Google API]" in result
    print(f"  ✓ API usage verified: {result}")
    
    # --- New Integrations ---
    
    # Register HA
    ha_int = HomeAssistantIntegration({"token": "long-lived-token", "host": "192.168.1.50"})
    mgr.register(ha_int)
    print("  ✓ Registered Home Assistant")
    
    # Register MCP
    mcp_int = MCPClientIntegration({"name": "filesystem_mcp", "command": "npx -y @modelcontextprotocol/server-filesystem"})
    mgr.register(mcp_int)
    print("  ✓ Registered MCP Client")
    
    # Connect them (start_all again to pick up new ones)
    await mgr.start_all()
    
    # Verify HA
    status = ha_int.get_status()
    assert status["connected"] is True
    res = await ha_int.call_service("light", "turn_on", {"entity_id": "all"})
    print(f"  ✓ HA usage verified: {res}")
    
    # Verify MCP
    status = mcp_int.get_status()
    assert status["connected"] is True
    tools = await mcp_int.list_tools()
    assert len(tools) > 0
    print(f"  ✓ MCP usage verified: Found {len(tools)} tools")
    
    # 4. Stop All
    await mgr.stop_all()
    status = mgr.get_all_status()
    assert status["google_workspace"]["connected"] is False
    print("  ✓ Disconnected successfully")
    
    print("  ✅ Integration Framework test passed")

def main():
    print("ARCHER Integration System Verification")
    print("=" * 50)
    
    try:
        asyncio.run(test_integration_Framework())
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()
