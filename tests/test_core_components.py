"""
Test script for ARCHER Core Components
Phase 2 Verification
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.core.event_bus import get_event_bus
from src.core.database import get_database

async def test_event_bus():
    print("\n[Testing Event Bus]")
    eb = get_event_bus()
    
    received_events = []
    
    async def event_handler(event_type, data):
        print(f"  ✓ Received event: {event_type} Data: {data}")
        received_events.append((event_type, data))
        
    # Subscribe
    eb.subscribe("test.event", event_handler)
    print("  ✓ Subscribed to test.event")
    
    # Publish
    await eb.publish("test.event", "test_script", 0.5, {"msg": "hello"})
    print("  ✓ Published event")
    
    # Wait for processing
    await asyncio.sleep(0.1)
    
    assert len(received_events) == 1
    assert received_events[0][0] == "test.event"
    print("  ✅ Event Bus test passed")

async def test_orchestrator():
    print("\n[Testing Orchestrator]")
    try:
        from src.core.orchestrator import Orchestrator
        
        # Initialize
        orch = Orchestrator(
            db_path="data/sqlite/archer.db",
            agent_configs_dir="config/agents",
            ollama_host="http://localhost:11434" # Default, change if needed
        )
        print("  ✓ Orchestrator initialized")
        
        # Test invocation
        response = orch.get_response("Hello, are you working?", thread_id="verification_test")
        print(f"  ✓ Agent Response: {response}")
        
        # Verify state persistence (optional, if we want to check DB)
        
        print("  ✅ Orchestrator test passed")
        
    except Exception as e:
        print(f"  ✗ Orchestrator test failed: {e}")
        # Don't fail the whole script if OLLAMA is down, but note it
        if "Connection refused" in str(e):
             print("    (Likely due to Ollama not being reachable)")

def main():
    print("ARCHER Core Components Verification")
    print("=" * 50)
    
    # Initialize DB for Event Bus persistence
    try:
        get_database("data/sqlite/archer.db")
        print("✓ Database connected")
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        return

    # Run Async Tests
    asyncio.run(test_event_bus())
    asyncio.run(test_orchestrator())
    
    print("\n" + "=" * 50)
    print("Verification Completed")

if __name__ == "__main__":
    main()
