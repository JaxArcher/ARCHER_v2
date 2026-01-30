"""
Test script for ARCHER Voice Pipeline.
Verifies STT -> AudioPipeline -> TTS flow.
"""

import asyncio
import sys
import logging
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.voice.audio_pipeline import AudioPipeline
from src.core.orchestrator import Orchestrator

# Configure Logging
logging.basicConfig(level=logging.INFO)

async def test_voice_pipeline():
    print("\n[Testing Voice Pipeline]")
    
    # Mock Orchestrator (since we didn't implement full specialized one yet)
    class MockOrchestrator:
        pass
    
    pipeline = AudioPipeline(MockOrchestrator())
    
    # 1. Start Pipeline
    await pipeline.start()
    print("  ✓ Pipeline started (Models loaded)")
    
    # 2. Simulate Audio Input
    # We send 10 bytes to trigger the "Hello ARCHER" mock path in STT
    mock_audio = b'\x01' * 10 
    print(f"  Simulating {len(mock_audio)} bytes of audio input...")
    
    response_audio = await pipeline.process_audio_chunk(mock_audio)
    
    # 3. Verify Response
    assert response_audio is not None
    assert len(response_audio) > 0
    print("  ✓ Received audio response from pipeline")
    
    # 4. Stop Pipeline
    await pipeline.stop()
    print("  ✓ Pipeline stopped")
    
    print("  ✅ Voice Pipeline test passed")

def main():
    print("ARCHER Voice System Verification")
    print("=" * 50)
    
    try:
        asyncio.run(test_voice_pipeline())
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()
