"""
STT Service (Speech-to-Text).
Uses Faster Whisper for real-time transcription.
"""

import logging
import asyncio
import numpy as np
from faster_whisper import WhisperModel

class STTService:
    """
    Speech to Text Service using Faster Whisper.
    """
    
    def __init__(self, model_size="base"):
        self.logger = logging.getLogger("STTService")
        self.model_loaded = False
        self.model_size = model_size
        self.model = None
        
    async def load_model(self):
        """Load Faster Whisper model"""
        self.logger.info(f"Loading Faster Whisper ({self.model_size})...")
        
        # Run in executor to avoid blocking
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self._load_model_sync)
        
        self.model_loaded = True
        self.logger.info("STT Model loaded")
        
    def _load_model_sync(self):
        """Synchronous model loading"""
        # Use CPU by default, can be changed to "cuda" if GPU available
        self.model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
        
    async def transcribe(self, audio_data: bytes) -> str:
        """
        Transcribe audio bytes to text.
        """
        if not self.model_loaded:
            await self.load_model()
            
        # Convert bytes to numpy array
        # Assuming audio_data is int16 PCM from PyAudio
        audio_np = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
        
        # Whisper expects 16kHz sample rate
        # We need at least ~1 second of audio for good results
        if len(audio_np) < 16000:  # Less than 1 second
            return None
            
        self.logger.debug(f"Transcribing {len(audio_data)} bytes ({len(audio_np)/16000:.2f}s)...")
        
        # Run transcription in executor
        loop = asyncio.get_event_loop()
        text = await loop.run_in_executor(None, self._transcribe_sync, audio_np)
        
        if text:
            self.logger.info(f"Transcribed: {text}")
        
        return text
        
    def _transcribe_sync(self, audio_np):
        """Synchronous transcription"""
        segments, info = self.model.transcribe(audio_np, language="en", vad_filter=True)
        
        # Combine all segments
        full_text = " ".join([segment.text for segment in segments]).strip()
        
        return full_text if full_text else None
