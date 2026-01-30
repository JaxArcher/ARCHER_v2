"""
Test script for ARCHER Proactive Engine
Verifies the full pipeline: Observation -> Pattern -> Concern -> Intervention
"""

import asyncio
import sys
import logging
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.proactive.proactive_engine import ProactiveEngine
from src.core.event_bus import get_event_bus
from src.core.database import get_database

# Configure Logging
logging.basicConfig(level=logging.INFO)

async def test_proactive_engine():
    print("\n[Testing Proactive Engine]")
    
    # Initialize DB
    try:
        get_database("data/sqlite/archer.db")
    except:
        pass
        
    eb = get_event_bus()
    pe = ProactiveEngine()
    
    # Capture Interventions
    interventions = []
    async def capture_intervention(event_type, data):
        print(f"  ✓ Intervention Triggered: {data.get('message')}")
        interventions.append(data)
        
    eb.subscribe("intervention.new", capture_intervention)
    
    # Start Engine
    await pe.start()
    print("  ✓ Proactive Engine started")
    
    # Simulate Observation (Sedentary for 70m)
    print("  Generating observation: Sitting for 70 minutes...")
    await eb.publish(
        event_type="observation.tier1",
        source="test_script",
        severity=0.0,
        metadata={
            "activity_type": "sitting",
            "duration_minutes": 70
        }
    )
    
    # Wait for processing
    await asyncio.sleep(0.5)
    
    # Verify
    await pe.stop()
    
    assert len(interventions) > 0
    assert "sedentary" in interventions[0].get("message", "").lower()
    print("  ✅ Proactive Engine test passed")

def main():
    print("ARCHER Proactive Engine Verification")
    print("=" * 50)
    
    try:
        asyncio.run(test_proactive_engine())
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()
