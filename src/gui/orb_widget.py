"""
Orb Widget.
Visual representation of ARCHER.
"""

from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QTimer, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QRadialGradient

class OrbWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(200, 200)
        
        # State
        self.state = "idle" # idle, listening, thinking, speaking
        
        # Animation
        self.pulse_phase = 0.0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(50) # 20 FPS
        
    def animate(self):
        self.pulse_phase += 0.1
        if self.pulse_phase > 6.28:
            self.pulse_phase = 0
        self.update()
        
    def set_state(self, new_state: str):
        self.state = new_state
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Color based on state
        if self.state == "listening":
            base_color = QColor(0, 255, 0) # Green
        elif self.state == "thinking":
            base_color = QColor(0, 0, 255) # Blue
        elif self.state == "speaking":
            base_color = QColor(255, 100, 100) # Red/Pink
        else: # idle
            base_color = QColor(100, 200, 255) # Cyan
            
        # Draw central orb
        rect = self.rect()
        center = rect.center()
        radius = min(rect.width(), rect.height()) / 3
        
        # Pulse effect
        import math
        pulse_factor = 1.0 + (math.sin(self.pulse_phase) * 0.1)
        radius *= pulse_factor
        
        grad = QRadialGradient(QPointF(center), radius)
        grad.setColorAt(0, base_color)
        grad.setColorAt(1, QColor(0, 0, 0, 0)) # Fade to transparent
        
        painter.setBrush(grad)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(center), radius, radius)
