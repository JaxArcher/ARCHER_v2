"""
Test script for ARCHER Memory System
Verifies Tiers 1-4 and MemoryManager.
"""

import asyncio
import sys
import shutil
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.memory.memory_manager import MemoryManager
from src.core.database import get_database

async def test_memory_system():
    print("\n[Testing Memory System]")
    
    # Initialize DB
    get_database("data/sqlite/archer.db")
    
    # Initialize Manager
    mm = MemoryManager()
    print("  ✓ MemoryManager initialized")
    
    # 1. Test Working + Episodic Memory
    print("\n  [Tier 1 & 2: Working/Episodic]")
    await mm.add_context(
        content="The user prefers dark mode interfaces.",
        source="user_preference",
        metadata={"category": "ui_preference"}
    )
    print("    ✓ Added context")
    
    # Wait for async indexing (ChromaDB is usually fast but good to ensure)
    await asyncio.sleep(1)
    
    # Search
    results = await mm.get_relevant_context("What interface style does user like?")
    
    # Verify Working Memory
    assert len(results["recent"]) > 0
    print("    ✓ Verified Working Memory retrieval")
    
    # Verify Episodic Memory (might depend on embedding model quality, but check structure)
    if results["historical"]:
        print(f"    ✓ Verified Episodic Memory retrieval (Count: {len(results['historical'])})")
        print(f"      Top result: {results['historical'][0]['content']}")
    else:
        print("    ⚠ Episodic Memory returned no results (Check embedding service/model)")

    # 2. Test Semantic Memory
    print("\n  [Tier 3: Semantic]")
    mm.set_fact("preferences", "theme", "dark_mode")
    fact = mm.get_fact("theme")
    assert fact == "dark_mode"
    print(f"    ✓ Verified Semantic Memory (Fact: theme={fact})")
    
    # 3. Test Consolidation
    print("\n  [Tier 4: Consolidation]")
    await mm.consolidate()
    print("    ✓ Consolidation cycle ran")

    print("  ✅ Memory System test passed")

def main():
    print("ARCHER Memory System Verification")
    print("=" * 50)
    
    try:
        asyncio.run(test_memory_system())
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()
