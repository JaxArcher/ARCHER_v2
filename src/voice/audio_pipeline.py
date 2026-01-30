"""
Audio Pipeline.
Orchestrates the Voice Loop: Mic -> STT -> Agent -> TTS -> Speaker.
"""

import logging
import asyncio
import os
from typing import Optional
from PyQt6.QtCore import QThread, pyqtSignal
import io

from src.core.orchestrator import Orchestrator
from .stt_service import STTService
from .tts_service import TTSService

class AudioCaptureThread(QThread):
    """
    Captures real audio from microphone using PyAudio.
    """
    audio_chunk = pyqtSignal(bytes)
    
    def __init__(self):
        super().__init__()
        self.running = False
        import pyaudio
        self.p = pyaudio.PyAudio()
        self.stream = None
        
    def run(self):
        self.running = True
        import pyaudio
        
        chunk_size = 1024
        format = pyaudio.paInt16
        channels = 1
        rate = 16000
        
        try:
            self.stream = self.p.open(format=format,
                                      channels=channels,
                                      rate=rate,
                                      input=True,
                                      frames_per_buffer=chunk_size)
                                      
            while self.running:
                if self.stream.is_active():
                    data = self.stream.read(chunk_size, exception_on_overflow=False)
                    self.audio_chunk.emit(data)
                
        except Exception as e:
            print(f"Microphone Error: {e}")
            
        finally:
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
            self.p.terminate()
    
    def stop(self):
        self.running = False
        self.wait()

class AudioPipeline:
    """
    Manages the real-time voice interaction loop.
    """
    
    def __init__(self, orchestrator: Orchestrator, gui_console=None):
        self.logger = logging.getLogger("AudioPipeline")
        self.orchestrator = orchestrator
        self.gui_console = gui_console
        
        self.stt = STTService(model_size="base")  # base model is ~150MB
        
        # TTS Engine - configurable via import
        from .tts_config import TTS_ENGINE
        tts_engine = os.getenv("TTS_ENGINE", TTS_ENGINE)
        self.tts = TTSService(engine=tts_engine)
        
        self.running = False
        
        # Audio Thread (for GUI non-blocking)
        self.capture_thread = None
        
        # Buffer for accumulating audio chunks
        self.audio_buffer = io.BytesIO()
        self.buffer_duration = 3.0  # Accumulate 3 seconds before transcribing
        self.sample_rate = 16000
        self.buffer_size_limit = int(self.sample_rate * 2 * self.buffer_duration)  # 16000 * 2 bytes * 3 sec
        
    async def start(self):
        """Start the voice loop components"""
        self.logger.info("Starting Audio Pipeline...")
        if self.gui_console: self.gui_console.log("Initializing Audio Pipeline...", "ARCHER")
        
        await self.stt.load_model()
        await self.tts.load_model()
        self.running = True
        
        if self.gui_console: self.gui_console.log("Ears & Voice Ready", "ARCHER")

    def start_listening(self):
        """Start capturing audio (Called by GUI Mic Button)"""
        if not self.running:
            pass
            
        self.logger.info("Mic ON - Listening...")
        if self.gui_console: self.gui_console.log("Listening...", "SYSTEM")
        
        # Reset buffer
        self.audio_buffer = io.BytesIO()
        
        # Start capture thread
        self.capture_thread = AudioCaptureThread()
        self.capture_thread.audio_chunk.connect(self.on_audio_chunk)
        self.capture_thread.start()

    def stop_listening(self):
        """Stop capturing audio"""
        self.logger.info("Mic OFF")
        if self.capture_thread:
            self.capture_thread.stop()
            self.capture_thread = None
        if self.gui_console: self.gui_console.log("Mic Muted", "SYSTEM")
    
    async def stop(self):
        """Stop the voice loop"""
        self.stop_listening()
        self.running = False
        self.logger.info("Stopped Audio Pipeline")

    def on_audio_chunk(self, audio_data: bytes):
        """Handle audio signal from thread"""
        # Accumulate in buffer
        self.audio_buffer.write(audio_data)
        
        # Check if we have enough audio
        if self.audio_buffer.tell() >= self.buffer_size_limit:
            # Get buffered audio
            buffered_audio = self.audio_buffer.getvalue()
            self.audio_buffer = io.BytesIO()  # Reset buffer
            
            # Process asynchronously
            asyncio.create_task(self.process_audio_chunk(buffered_audio))

    async def process_audio_chunk(self, audio_data: bytes) -> Optional[bytes]:
        """
        Process accumulated audio chunk.
        """
        if not self.running:
            return None
            
        # 1. STT
        self.logger.info(f"Processing {len(audio_data)} bytes of audio...")
        if self.gui_console: 
            self.gui_console.log("Hearing...", "ARCHER")
        
        text = await self.stt.transcribe(audio_data)
        
        if not text:
            self.logger.debug("No speech detected")
            return None
        
        self.logger.info(f"User said: {text}")
        if self.gui_console: self.gui_console.log(f"User: {text}", "USER")
            
        # 2. Orchestrator
        response_text = f"I heard you say: {text}" 
        
        if self.gui_console: self.gui_console.log(f"Thinking...", "ARCHER")
        
        # 3. TTS
        audio_out = await self.tts.speak(response_text)
        
        if self.gui_console: self.gui_console.log(f"Speaking: {response_text}", "ARCHER")
        return audio_out
