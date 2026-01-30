"""
Test script for ARCHER Observer System
Verifies start/stop and event publishing.
"""

import asyncio
import sys
import logging
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.observer.observer_manager import ObserverManager
from src.core.event_bus import get_event_bus
from src.core.database import get_database

# Configure Logging
logging.basicConfig(level=logging.INFO)

async def test_observer_system():
    print("\n[Testing Observer System]")
    
    # Initialize DB (needed for EventBus persistence)
    try:
        get_database("data/sqlite/archer.db")
    except:
        pass # Likely already initialized if using singleton
        
    # Subscribe to events to verify they fire
    eb = get_event_bus()
    received_events = []
    
    async def capture_event(event_type, data):
        print(f"  ✓ Event Received: {event_type}")
        received_events.append(event_type)
        
    eb.subscribe("observation.tier0", capture_event)
    eb.subscribe("observation.tier1", capture_event)
    
    # Initialize Observer
    om = ObserverManager() # No MemoryManager for pure observer test
    print("  ✓ ObserverManager initialized")
    
    # Start Loops
    await om.start()
    print("  ✓ Loops started. Waiting for events...")
    
    # Wait enough time for at least one Tier 0 event (immediate) and manually trigger Tier 1 logic if needed?
    # Actually, in the code, Tier 0 runs immediately then sleeps 30s. Tier 1 runs immediately then sleeps 5m.
    # So both should fire once immediately.
    
    await asyncio.sleep(2)
    
    # Stop Loops
    await om.stop()
    print("  ✓ Loops stopped")
    
    # Verify
    assert "observation.tier0" in received_events
    assert "observation.tier1" in received_events
    print("  ✅ Observer System test passed")

def main():
    print("ARCHER Observer System Verification")
    print("=" * 50)
    
    try:
        asyncio.run(test_observer_system())
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()
