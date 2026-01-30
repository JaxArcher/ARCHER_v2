"""
Console Widget.
Displays conversation logs.
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTextEdit
from PyQt6.QtCore import Qt

class ConsoleWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0,0,0,0)
        
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        self.text_area.setStyleSheet("""
            QTextEdit {
                background-color: rgba(0, 0, 0, 150);
                color: white;
                border: none;
                font-family: Consolas, monospace;
            }
        """)
        
        self.layout.addWidget(self.text_area)
        
    def log(self, message: str, level: str = "INFO"):
        """Append log message"""
        import datetime
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        color = "white"
        if level == "ERROR": color = "red"
        if level == "USER": color = "#00FF00" # Green
        if level == "ARCHER": color = "#00FFFF" # Cyan
        
        html = f'<span style="color:#888;">[{timestamp}]</span> <span style="color:{color};"><b>{level}:</b> {message}</span>'
        self.text_area.append(html)
