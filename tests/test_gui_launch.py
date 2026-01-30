"""
Test script for ARCHER GUI Launch.
Verifies MainWindow instantiation.
"""

import sys
import pytest
from PyQt6.QtWidgets import QApplication
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.gui.main_window import MainWindow

def test_gui_instantiation():
    print("\n[Testing GUI Instantiation]")
    
    # Create App (required for widgets)
    # We must ensure only one instance exists in checking
    app = QApplication.instance()
    if not app:
        app = QApplication(sys.argv)
    
    # Instantiate Main Window
    window = MainWindow()
    assert window is not None
    print("  ✓ MainWindow instantiated")
    
    # Check Components
    assert window.orb is not None
    print("  ✓ OrbWidget found")
    
    assert window.console is not None
    print("  ✓ ConsoleWidget found")
    
    # Check default state
    assert window.orb.state == "idle"
    print("  ✓ Initial state verified")
    
    # Clean up
    window.close()
    
    print("  ✅ GUI Launch test passed")

if __name__ == "__main__":
    test_gui_instantiation()
