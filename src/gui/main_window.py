"""
Main Window.
Combines Orb, Console, and Controls.
"""

from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton
from PyQt6.QtCore import Qt

from .orb_widget import OrbWidget
from .console_widget import ConsoleWidget

class MainWindow(QMainWindow):
    def __init__(self, pipeline=None):
        super().__init__()
        self.pipeline = pipeline
        
        self.setWindowTitle("ARCHER")
        self.resize(400, 600)
        
        # Transparent background for desktop overlay feel
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        
        # Central Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        central_widget.setStyleSheet("background-color: rgba(0, 0, 0, 100); border-radius: 20px;")
        
        layout = QVBoxLayout(central_widget)
        
        # 1. Top Bar (Simulate title bar since frameless)
        top_bar = QHBoxLayout()
        self.close_btn = QPushButton("X")
        self.close_btn.setFixedSize(30, 30)
        self.close_btn.setStyleSheet("background-color: red; color: white; border-radius: 15px;")
        self.close_btn.clicked.connect(self.close)
        top_bar.addStretch()
        top_bar.addWidget(self.close_btn)
        
        layout.addLayout(top_bar)
        
        # 2. Orb
        self.orb = OrbWidget()
        layout.addWidget(self.orb, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # 3. Console
        self.console = ConsoleWidget()
        layout.addWidget(self.console, stretch=1)
        
        # 4. Controls
        controls = QHBoxLayout()
        self.btn_mic = QPushButton("Mic: OFF")
        self.btn_mic.setCheckable(True)
        self.btn_mic.clicked.connect(self.toggle_mic)
        
        controls.addWidget(self.btn_mic)
        layout.addLayout(controls)
        
        # Initial Log
        self.console.log("System Initialized", "SYSTEM")
    
    def toggle_mic(self, checked):
        if checked:
            self.btn_mic.setText("Mic: ON")
            self.orb.set_state("listening")
            self.console.log("Microphone activate", "SYSTEM")
            if self.pipeline:
                self.pipeline.start_listening()
        else:
            self.btn_mic.setText("Mic: OFF")
            self.orb.set_state("idle")
            self.console.log("Microphone standby", "SYSTEM")
            if self.pipeline:
                self.pipeline.stop_listening()
    
    def closeEvent(self, event):
        # Stop pipeline on close
        if self.pipeline:
             self.pipeline.stop_listening()
        super().closeEvent(event)
            
    # Allow dragging frameless window
    def mousePressEvent(self, event):
        self.oldPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        delta = event.globalPosition().toPoint() - self.oldPos
        self.move(self.x() + delta.x(), self.y() + delta.y())
        self.oldPos = event.globalPosition().toPoint()
