"""
TTS Service (Text-to-Speech).
Supports multiple TTS engines: Piper, Bark, Coqui-TTS.
"""

import logging
import asyncio
import numpy as np
import sounddevice as sd
from pathlib import Path
from typing import Optional

class TTSService:
    """
    Text to Speech Service with multiple backend support.
    """
    
    def __init__(self, engine="piper", voice_model=None):
        """
        Initialize TTS Service.
        
        Args:
            engine: TTS engine to use ("piper", "bark", "coqui")
            voice_model: Optional voice model name
        """
        self.logger = logging.getLogger("TTSService")
        self.engine_name = engine.lower()
        self.voice_model = voice_model
        self.model_loaded = False
        self.engine = None
        
        # Default voice models
        self.default_voices = {
            "piper": "en_US-lessac-medium",
            "bark": "v2/en_speaker_6",
            "coqui": "tts_models/en/ljspeech/tacotron2-DDC",
            "chattts": "default",
            "docker_api": "http://localhost:5501/tts"
        }
        
        if self.voice_model is None:
            self.voice_model = self.default_voices.get(self.engine_name, "")
        
        # Override with config if available
        if self.engine_name == "docker_api":
            try:
                from .tts_config import DOCKER_TTS_URL
                if DOCKER_TTS_URL:
                    self.voice_model = DOCKER_TTS_URL
            except ImportError:
                pass  # Use default
        
    async def load_model(self):
        """Initialize TTS engine"""
        self.logger.info(f"Loading {self.engine_name.upper()} TTS ({self.voice_model})...")
        
        # Run in executor to avoid blocking
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self._load_model_sync)
        
        self.model_loaded = True
        self.logger.info(f"{self.engine_name.upper()} TTS loaded")
        
    def _load_model_sync(self):
        """Synchronous model loading with RTX 5080 support"""
        if self.engine_name == "piper":
            from piper import PiperVoice
            
            # Use local model path
            model_path = Path("models/piper/en_US-lessac-medium.onnx")
            config_path = Path("models/piper/en_US-lessac-medium.onnx.json")
            
            if not model_path.exists():
                raise FileNotFoundError(
                    f"Piper model not found at {model_path}. "
                    "Please download from https://huggingface.co/rhasspy/piper-voices"
                )
            
            # Try to load with CUDA for RTX 5080
            try:
                import torch
                if torch.cuda.is_available():
                    self.logger.info(f"Loading Piper with CUDA (RTX 5080) - CUDA {torch.version.cuda}")
                    self.engine = PiperVoice.load(str(model_path), config_path=str(config_path), use_cuda=True)
                    self.logger.info("✅ Piper loaded with CUDA acceleration")
                else:
                    self.logger.info("CUDA not available, loading Piper on CPU")
                    self.engine = PiperVoice.load(str(model_path), config_path=str(config_path), use_cuda=False)
            except Exception as cuda_error:
                self.logger.warning(f"CUDA load failed: {cuda_error}, falling back to CPU")
                self.engine = PiperVoice.load(str(model_path), config_path=str(config_path), use_cuda=False)
            
            self.sample_rate = 22050
            
        elif self.engine_name == "bark":
            from bark import SAMPLE_RATE, generate_audio, preload_models
            preload_models()
            self.engine = "bark"  # Bark is stateless
            self.sample_rate = SAMPLE_RATE
            
        elif self.engine_name == "coqui":
            from TTS.api import TTS
            self.engine = TTS(self.voice_model)
            self.sample_rate = 22050
            
        elif self.engine_name == "chattts":
            import ChatTTS
            self.engine = ChatTTS.Chat()
            self.engine.load(compile=False)
            self.sample_rate = 24000
            
        elif self.engine_name == "docker_api":
            # Docker TTS API - no model to load, just set endpoint
            self.engine = self.voice_model  # API endpoint URL
            self.sample_rate = 22050
            
        else:
            raise ValueError(f"Unknown TTS engine: {self.engine_name}")
        
    async def speak(self, text: str) -> bytes:
        """
        Synthesize and speak text through system audio.
        """
        if not self.model_loaded:
            await self.load_model()
            
        self.logger.info(f"Speaking ({self.engine_name}): '{text}'")
        
        # Run synthesis in executor
        loop = asyncio.get_event_loop()
        audio_data = await loop.run_in_executor(None, self._synthesize_sync, text)
        
        # Play audio
        if audio_data is not None and len(audio_data) > 0:
            sd.play(audio_data, self.sample_rate)
            sd.wait()
        
        return audio_data.tobytes() if audio_data is not None else b''
        
    def _synthesize_sync(self, text: str) -> Optional[np.ndarray]:
        """Synchronous speech synthesis with RTX 5080 optimizations"""
        
        if self.engine_name == "piper":
            try:
                # Piper TTS Fix: Ensure proper text preprocessing and chunk handling
                self.logger.info(f"Piper TTS: Processing text: '{text}'")
                
                # Text preprocessing for Piper
                if not text or len(text.strip()) == 0:
                    self.logger.warning("Piper TTS: Empty text input")
                    return None
                
                # Clean and normalize text
                clean_text = text.strip()
                if len(clean_text) == 0:
                    self.logger.warning("Piper TTS: Text became empty after cleaning")
                    return None
                
                # Piper synthesize returns a generator - consume it completely
                audio_chunks = []
                chunk_count = 0
                total_samples = 0
                
                # Debug: Log the start of synthesis
                self.logger.debug(f"Piper TTS: Starting synthesis for '{clean_text[:50]}...'")
                
                for chunk in self.engine.synthesize(clean_text):
                    chunk_count += 1
                    
                    # Handle different chunk types that Piper might yield
                    if isinstance(chunk, np.ndarray):
                        # Direct numpy array
                        audio_chunks.append(chunk)
                        total_samples += len(chunk)
                    elif isinstance(chunk, bytes):
                        # Raw bytes - convert to numpy array
                        chunk_array = np.frombuffer(chunk, dtype=np.int16)
                        audio_chunks.append(chunk_array)
                        total_samples += len(chunk_array)
                    elif hasattr(chunk, '__array__'):
                        # Object with array interface
                        chunk_array = np.array(chunk)
                        audio_chunks.append(chunk_array)
                        total_samples += len(chunk_array)
                    elif hasattr(chunk, 'tobytes'):
                        # Object with tobytes method
                        chunk_array = np.frombuffer(chunk.tobytes(), dtype=np.int16)
                        audio_chunks.append(chunk_array)
                        total_samples += len(chunk_array)
                    else:
                        # Debug unknown chunk type
                        if chunk_count == 1:  # Only log once
                            self.logger.debug(f"Unknown chunk type: {type(chunk)}")
                        # Try to convert to bytes
                        try:
                            chunk_array = np.frombuffer(bytes(chunk), dtype=np.int16)
                            audio_chunks.append(chunk_array)
                            total_samples += len(chunk_array)
                        except:
                            chunk_array = np.frombuffer(str(chunk).encode(), dtype=np.int16)
                            audio_chunks.append(chunk_array)
                            total_samples += len(chunk_array)

                # Debug: Log synthesis results
                self.logger.debug(f"Piper TTS: Received {chunk_count} chunks, {total_samples} total samples")
                
                if audio_chunks and total_samples > 0:
                    # Concatenate all chunks and convert to float32
                    audio_data = np.concatenate(audio_chunks).astype(np.float32) / 32768.0
                    
                    # Validate the audio
                    if len(audio_data) < 100:  # Less than 100 samples is suspicious
                        self.logger.warning(f"Piper TTS: Generated only {len(audio_data)} samples - this seems too short")
                    
                    self.logger.info(f"Piper TTS: Generated {len(audio_data)} samples from {chunk_count} chunks")
                    return audio_data
                else:
                    self.logger.error(f"Piper TTS: No valid audio generated (chunks: {chunk_count}, samples: {total_samples})")
                    return None
                
            except Exception as e:
                self.logger.error(f"Piper TTS synthesis failed: {e}")
                import traceback
                traceback.print_exc()
                return None
            # Piper synthesize returns a generator
            audio_chunks = []
            for chunk in self.engine.synthesize(text):
                # The chunk itself might be the numpy array, or it's an object
                # Let's check and handle both cases
                if isinstance(chunk, np.ndarray):
                    audio_chunks.append(chunk)
                elif hasattr(chunk, '__array__'):
                    # Try to convert to array
                    audio_chunks.append(np.array(chunk))
                else:
                    # It's likely a bytes-like object
                    # Print debug info first time
                    if len(audio_chunks) == 0:
                        self.logger.debug(f"Chunk type: {type(chunk)}, dir: {dir(chunk)}")
                    # Try direct array conversion
                    audio_chunks.append(np.frombuffer(chunk, dtype=np.int16))
            
            if audio_chunks:
                # Concatenate all chunks and convert to float32
                audio_data = np.concatenate(audio_chunks).astype(np.float32) / 32768.0
                return audio_data
            
            return None
                
        elif self.engine_name == "bark":
            from bark import generate_audio
            # Bark generates directly
            audio_data = generate_audio(text, history_prompt=self.voice_model)
            return audio_data
            
        elif self.engine_name == "coqui":
            # Coqui-TTS direct synthesis
            # Use tts_to_numpy method if available, otherwise synthesize
            wav = self.engine.tts(text)
            # wav is already a numpy array
            if isinstance(wav, list):
                wav = np.array(wav)
            return wav.astype(np.float32)
            
        elif self.engine_name == "chattts":
            # ChatTTS synthesis
            # ChatTTS is sensitive to punctuation - sanitize text
            import re
            # Remove or replace problematic characters
            sanitized_text = text.replace("'", "").replace(":", ",").replace("?", ".").replace("!", ".")
            # Limit length to avoid tensor issues
            if len(sanitized_text) > 100:
                sanitized_text = sanitized_text[:100]
            
            wavs = self.engine.infer([sanitized_text])
            # wavs is a list of tensors, get first one
            if wavs and len(wavs) > 0:
                wav_tensor = wavs[0]
                # Convert torch tensor to numpy
                import torch
                if isinstance(wav_tensor, torch.Tensor):
                    wav_np = wav_tensor.cpu().numpy().squeeze()
                else:
                    wav_np = np.array(wav_tensor).squeeze()
                return wav_np.astype(np.float32)
            return None
            
        elif self.engine_name == "docker_api":
            # Docker TTS API call with RTX 5080 optimizations
            # Supports both Piper and Coqui TTS endpoints
            import requests
            import scipy.io.wavfile as wavfile
            import io
            try:
                self.logger.info(f"Sending TTS request to {self.engine} for RTX 5080")
                
                # Determine if this is Coqui TTS (XTTS v2) based on URL
                is_coqui = "5503" in self.engine or "coqui" in self.engine.lower()
                
                if is_coqui:
                    # Coqui TTS requires speaker_wav and language
                    payload = {
                        "text": text,
                        "speaker_wav": "default_speaker.wav",  # Coqui auto-generates this
                        "language": "en"
                    }
                    self.logger.info("Using Coqui TTS (XTTS v2) with RTX 5080")
                else:
                    # Piper TTS simple payload
                    payload = {"text": text}
                    self.logger.info("Using Piper TTS with RTX 5080")
                
                response = requests.post(
                    self.engine,
                    json=payload,
                    timeout=60  # Increased timeout for GPU processing
                )
                
                if response.status_code == 200:
                    # Response is WAV audio file
                    audio_bytes = response.content
                    
                    if not audio_bytes or len(audio_bytes) == 0:
                        self.logger.error("❌ RTX 5080 TTS: Received empty audio response")
                        return None
                    
                    # Check if it's a valid WAV file
                    if not (audio_bytes.startswith(b'RIFF') and b'WAVE' in audio_bytes[:12]):
                        self.logger.error(f"❌ RTX 5080 TTS: Invalid WAV format. First bytes: {audio_bytes[:20]}")
                        return None
                    
                    # Decode WAV file with error handling
                    try:
                        wav_io = io.BytesIO(audio_bytes)
                        sample_rate, audio_data = wavfile.read(wav_io)
                        
                        # Convert to float32
                        if audio_data.dtype == np.int16:
                            audio_np = audio_data.astype(np.float32) / 32768.0
                        else:
                            audio_np = audio_data.astype(np.float32)
                        
                        if len(audio_np) > 0:
                            self.logger.info(f"✅ RTX 5080 TTS: Received {len(audio_np)} samples at {sample_rate}Hz")
                            
                            # Validate audio length
                            duration = len(audio_np) / sample_rate
                            if duration < 0.5:  # Less than 0.5 seconds is suspicious
                                self.logger.warning(f"⚠️  RTX 5080 TTS: Very short audio ({duration:.2f}s)")
                            
                            return audio_np
                        else:
                            self.logger.error("❌ RTX 5080 TTS: Audio data is empty after decoding")
                            return None
                            
                    except Exception as wav_error:
                        self.logger.error(f"❌ RTX 5080 TTS: WAV decoding failed: {wav_error}")
                        import traceback
                        traceback.print_exc()
                        return None
                else:
                    self.logger.error(f"Docker TTS API returned status {response.status_code}: {response.text}")
                    
            except Exception as e:
                self.logger.error(f"❌ RTX 5080 Docker TTS API error: {e}")
                import traceback
                traceback.print_exc()
            return None
        
        return None
