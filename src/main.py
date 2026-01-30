"""
ARCHER Main Entry Point.
Launches the GUI and initializes subsystems.
"""

import sys
import logging
import asyncio
import qasync
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from PyQt6.QtWidgets import QApplication
from src.gui.main_window import MainWindow
from src.voice.audio_pipeline import AudioPipeline
from src.core.orchestrator import Orchestrator

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

def main():
    logger = logging.getLogger("Main")
    logger.info("Starting ARCHER...")
    
    app = QApplication(sys.argv)
    loop = qasync.QEventLoop(app)
    asyncio.set_event_loop(loop)
    
    # Initialize Core (Mock for now, needs DB path from Phase 1)
    # Using dummy path for Orchestrator as it uses MemorySaver
    orchestrator = Orchestrator("d:/ARCHER.db", "d:/ARCHER_v2/src/agents/configs")
    
    # Create Window first to get Console
    window = MainWindow()
    
    # Initialize Pipeline connected to GUI Console
    pipeline = AudioPipeline(orchestrator, gui_console=window.console)
    window.pipeline = pipeline
    
    # Start Pipeline (Async)
    async def bootstrap():
        await pipeline.start()
        window.show()
    
    with loop:
        loop.run_until_complete(bootstrap())
        loop.run_forever()
    
    logger.info("GUI Launched")

if __name__ == "__main__":
    main()
