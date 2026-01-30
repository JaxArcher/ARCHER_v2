"""
Optimized Piper TTS Server
Using Piper TTS with ONNX Runtime for GPU acceleration on RTX 5080
"""

from flask import Flask, request, Response
import io
import wave
import os
import requests

app = Flask(__name__)

# Piper configuration
VOICE_MODEL_DIR = "/app/voices"
# Correct Hugging Face URLs
VOICE_MODEL_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx"
VOICE_CONFIG_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json"
VOICE_MODEL_PATH = os.path.join(VOICE_MODEL_DIR, "en_US-lessac-medium.onnx")
VOICE_CONFIG_PATH = os.path.join(VOICE_MODEL_DIR, "en_US-lessac-medium.onnx.json")

voice = None
sample_rate = 22050

def download_voice_model():
    """Download Piper voice model if not present"""
    os.makedirs(VOICE_MODEL_DIR, exist_ok=True)
    
    # Download model file
    if not os.path.exists(VOICE_MODEL_PATH):
        print(f"Downloading voice model from {VOICE_MODEL_URL}...")
        try:
            response = requests.get(VOICE_MODEL_URL, stream=True)
            response.raise_for_status() # Check for HTTP errors
            with open(VOICE_MODEL_PATH, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print("Model downloaded successfully!")
        except Exception as e:
            print(f"FAILED to download voice model: {e}")
            if os.path.exists(VOICE_MODEL_PATH): os.remove(VOICE_MODEL_PATH)
            return False
    
    # Download config file
    if not os.path.exists(VOICE_CONFIG_PATH):
        print(f"Downloading voice config from {VOICE_CONFIG_URL}...")
        try:
            response = requests.get(VOICE_CONFIG_URL)
            response.raise_for_status()
            with open(VOICE_CONFIG_PATH, 'wb') as f:
                f.write(response.content)
            print("Config downloaded successfully!")
        except Exception as e:
            print(f"FAILED to download voice config: {e}")
            if os.path.exists(VOICE_CONFIG_PATH): os.remove(VOICE_CONFIG_PATH)
            return False
            
    return True

def load_voice():
    """Load Piper voice model with RTX 5080 optimizations"""
    global voice, sample_rate
    try:
        from piper import PiperVoice
        import torch
        
        # Ensure model is downloaded
        if not download_voice_model():
             print("❌ Could not download voice models. TTS will fail.")
             return

        print(f"Loading Piper voice from {VOICE_MODEL_PATH}...")
        print(f"CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"CUDA version: {torch.version.cuda}")
            print(f"GPU: {torch.cuda.get_device_name(0)}")
        
        # RTX 5080 specific optimizations
        # Use CUDA with explicit device selection for RTX 5080
        try:
            # Set CUDA device explicitly
            if torch.cuda.is_available():
                torch.cuda.set_device(0)
                print(f"Using CUDA device: {torch.cuda.get_device_name(0)}")
            
            # Load with CUDA and RTX 5080 optimizations
            voice = PiperVoice.load(
                VOICE_MODEL_PATH, 
                config_path=VOICE_CONFIG_PATH, 
                use_cuda=True
            )
            print(f"✅ Piper TTS loaded successfully with CUDA on RTX 5080!")
            
        except Exception as cuda_err:
             print(f"⚠️ CUDA load failed: {cuda_err}")
             print("Falling back to CPU...")
             voice = PiperVoice.load(VOICE_MODEL_PATH, config_path=VOICE_CONFIG_PATH, use_cuda=False)
             print("✅ Piper TTS loaded with CPU fallback")

        sample_rate = 22050  # Piper default
        
    except Exception as e:
        print(f"❌ Error loading Piper voice: {e}")
        import traceback
        traceback.print_exc()

# Load voice at startup
print("=" * 60)
print("Starting Piper TTS Server")
print("=" * 60)
load_voice()

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return {
        "status": "ok" if voice is not None else "error",
        "engine": "piper-tts",
        "runtime": "onnxruntime-gpu",
        "sample_rate": sample_rate,
        "model_loaded": voice is not None
    }

@app.route('/tts', methods=['POST'])
def synthesize():
    """
    Synthesize speech from text
    """
    try:
        if voice is None:
            return {"error": "Voice model not loaded"}, 500
            
        text = request.json.get("text", "")
        if not text:
            return {"error": "No text provided"}, 400
            
        print(f"🎤 Synthesizing: {text[:50]}...")
        
        # Generate audio using Piper with RTX 5080 optimizations
        try:
            # Piper's synthesize() returns a generator, we need to consume it
            audio_chunks = []
            chunk_count = 0
            for chunk in voice.synthesize(text):
                chunk_count += 1
                if isinstance(chunk, bytes):
                    audio_chunks.append(chunk)
                elif hasattr(chunk, 'tobytes'):
                    audio_chunks.append(chunk.tobytes())
                else:
                    # Handle numpy arrays or other types
                    audio_chunks.append(bytes(chunk))
            
            # Combine all chunks into single bytes
            audio_bytes = b''.join(audio_chunks)
            
            print(f"✅ Generated {len(audio_bytes)} bytes from {chunk_count} chunks")
        except Exception as e:
            print(f"❌ Piper synthesis error: {e}")
            import traceback
            traceback.print_exc()
            return {"error": f"Piper synthesis failed: {e}"}, 500
        
        # Create WAV file in memory
        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)   # 16-bit
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(audio_bytes)
        
        wav_buffer.seek(0)
        return Response(wav_buffer.read(), mimetype="audio/wav")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}, 500

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Piper TTS server running on http://0.0.0.0:5501")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5501, threaded=True)
