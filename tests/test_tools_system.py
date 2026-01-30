"""
Test script for ARCHER Tool System
Verifies Registry and File Tools.
"""

import sys
import os
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.tools.registry import get_tool_registry
from src.tools.implementations.file_tools import register_file_tools
from src.tools.implementations.pc_control import register_pc_tools
from src.tools.implementations.web_tools import register_web_tools
from src.tools.implementations.calendar_tools import register_calendar_tools
from src.tools.implementations.email_tools import register_email_tools
from src.tools.implementations.messaging_tools import register_messaging_tools
from src.tools.implementations.health_tools import register_health_tools
from src.tools.implementations.finance_tools import register_finance_tools
from src.tools.implementations.knowledge_tools import register_knowledge_tools
from src.tools.implementations.smart_home_tools import register_smart_home_tools

def test_tools_system():
    print("\n[Testing Tool System]")
    
    # 1. Register Tools
    register_file_tools()
    registry = get_tool_registry()
    print(f"  ✓ Registry initialized with {len(registry.list_tools())} tools")
    
    # 2. Verify Lookup
    tool = registry.get_tool("file.write")
    assert tool is not None
    assert tool.requires_confirmation is True
    print("  ✓ Tool lookup verified (file.write)")
    
    # 3. Test Execution (Write)
    test_file = "test_tool_output.txt"
    print(f"  Executing file.write to {test_file}...")
    result = tool.execute({"filepath": test_file, "content": "Hello from Tool System!"})
    print(f"    Result: {result}")
    
    assert os.path.exists(test_file)
    print("  ✓ verified file creation")
    
    # 4. Test Execution (Read)
    read_tool = registry.get_tool("file.read")
    content = read_tool.execute({"filepath": test_file})
    assert content == "Hello from Tool System!"
    print(f"  ✓ verified file read: '{content}'")
    
    # Cleanup
    os.remove(test_file)
    print("  ✓ Cleanup complete")
    
    # 5. Test PC Tools
    register_pc_tools()
    print(f"  ✓ PC Tools registered. Total tools: {len(registry.list_tools())}")
    
    launch_tool = registry.get_tool("pc.launch_app")
    res = launch_tool.execute({"app_name": "Notepad"})
    assert "Launched" in res
    print(f"  ✓ PC Launch verified: {res}")
    
    # 6. Test Web Tools
    register_web_tools()
    print(f"  ✓ Web Tools registered. Total tools: {len(registry.list_tools())}")
    
    search_tool = registry.get_tool("web.search")
    res = search_tool.execute({"query": "Python"})
    assert "Result A" in res
    print(f"  ✓ Web Search verified: {res}")

    # 7. Test Communication Tools
    register_calendar_tools()
    register_email_tools()
    register_messaging_tools()
    
    tools = registry.list_tools()
    print(f"  ✓ Communication Tools registered. Total tools: {len(tools)}")
    
    # Verify Calendar
    cal_tool = registry.get_tool("calendar.create_event")
    res = cal_tool.execute({"title": "Meeting", "start_time": "10:00"})
    assert "Created event" in res
    print(f"  ✓ Calendar verified: {res}")
    
    # Verify Email
    email_tool = registry.get_tool("email.read")
    res = email_tool.execute({"email_id": "123"})
    assert "Subject: Hello" in res
    print(f"  ✓ Email verified: {res}")
    
    # Verify Messaging
    sms_tool = registry.get_tool("sms.send")
    res = sms_tool.execute({"to": "555-0199", "message": "Hi"})
    assert "Sent SMS" in res
    print(f"  ✓ SMS verified: {res}")

    # 8. Test Specialized Tools
    register_health_tools()
    register_finance_tools()
    register_knowledge_tools()
    register_smart_home_tools()
    
    tools = registry.list_tools()
    print(f"  ✓ All Tools registered. Total tools: {len(tools)}")
    
    # Verify Health
    assert "Logged nutrition" in registry.get_tool("health.track_nutrition").execute({"item": "Apple", "quantity": "1"})
    print("  ✓ Health verified")

    # Verify Finance
    assert "Balance:" in registry.get_tool("finance.get_balance").execute({})
    print("  ✓ Finance verified")
    
    # Verify Knowledge
    assert "Captured" in registry.get_tool("knowledge.capture").execute({"content": "Idea", "source": "Brain"})
    print("  ✓ Knowledge verified")
    
    # Verify Smart Home
    assert "Device Light turned on" in registry.get_tool("home.device_control").execute({"device_id": "Light", "action": "on"})
    print("  ✓ Smart Home verified")

    print("  ✅ Tool System test passed")

if __name__ == "__main__":
    test_tools_system()
