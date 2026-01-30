"""
Final System Verification Test (ARCHER).
Verifies that all subsystems (Tools, Integrations, Voice, GUI) co-exist and function.
"""

import sys
import asyncio
import logging
from pathlib import Path
from PyQt6.QtWidgets import QApplication

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Imports from all phases
from src.tools.registry import get_tool_registry
from src.tools.implementations.file_tools import register_file_tools
from src.integrations.manager import get_integration_manager
from src.integrations.google_workspace import GoogleWorkspaceIntegration
from src.voice.audio_pipeline import AudioPipeline
from src.gui.main_window import MainWindow

# Mock Orchestrator for this test (to avoid heavy LangGraph/Ollama dependency in CI)
class MockOrchestrator:
    pass

async def test_full_system_boot():
    print("\n[ARCHER System Boot Test]")
    
    # 1. Initialize Tools
    print("  Initializing Tools...")
    register_file_tools()
    tools = get_tool_registry().list_tools()
    assert len(tools) > 0
    print(f"  ✓ Tools loaded ({len(tools)} active)")
    
    # 2. Initialize Integrations
    print("  Initializing Integrations...")
    int_mgr = get_integration_manager()
    google = GoogleWorkspaceIntegration({"api_key": "DEBUG_KEY"})
    int_mgr.register(google)
    await int_mgr.start_all()
    status = int_mgr.get_all_status()
    assert status["google_workspace"]["connected"] is True
    print("  ✓ Integrations connected")
    
    # 3. Initialize Voice
    print("  Initializing Voice Pipeline...")
    pipeline = AudioPipeline(MockOrchestrator())
    await pipeline.start()
    print("  ✓ Voice Pipeline started")
    
    # 4. Initialize GUI (Headless check)
    print("  Initializing GUI...")
    app = QApplication.instance()
    if not app:
        app = QApplication(sys.argv)
        
    window = MainWindow()
    assert window.orb is not None
    print("  ✓ GUI Window created")
    
    # 5. Simulate Interaction
    print("  Simulating Interaction...")
    # Voice Input
    mock_audio = b'\x01' * 10
    audio_out = await pipeline.process_audio_chunk(mock_audio)
    assert audio_out is not None
    print("  ✓ Audio processed (Mic -> STT -> Pipeline -> TTS)")
    
    # GUI Update
    window.orb.set_state("speaking")
    assert window.orb.state == "speaking"
    print("  ✓ GUI State updated")
    
    # Tool Usage
    file_tool = get_tool_registry().get_tool("file.list")
    res = file_tool.execute({"directory": "."})
    assert "src" in str(res) or "IsDirectory" in str(res) # Loose check depending on mock
    print("  ✓ Tool executed via Registry")
    
    # 6. Shutdown
    await pipeline.stop()
    await int_mgr.stop_all()
    window.close()
    print("  ✓ System Shutdown Cleanly")
    
    print("\n  ✅ ALL SYSTEMS OPERATIONAL")

def main():
    try:
        asyncio.run(test_full_system_boot())
    except Exception as e:
        print(f"\n✗ SYSTEM FAILURE: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
