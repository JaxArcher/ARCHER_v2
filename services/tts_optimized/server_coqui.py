"""
Coqui TTS (XTTS v2) Server
Optimized for RTX 5080
"""
from flask import Flask, request, Response
import io
import wave
import torch
import os
import numpy as np
from TTS.api import TTS

# --- RTX 5080/PyTorch 2.6+ COMPATIBILITY PATCH ---
# Monkey patch torch.load to default weights_only=False
# PyTorch 2.6+ changed the default to True, which breaks Coqui TTS checkpoint loading
# because the checkpoints contain classes not in the safe globals allowlist.
if hasattr(torch, 'load'):
    _original_load = torch.load
    def _safe_load(*args, **kwargs):
        if 'weights_only' not in kwargs:
            kwargs['weights_only'] = False
        return _original_load(*args, **kwargs)
    torch.load = _safe_load
    print("✅ PATCHED: torch.load defaults to weights_only=False for Coqui TTS compatibility")
# -------------------------------------------------

app = Flask(__name__)

# Configuration
MODEL_NAME = "tts_models/multilingual/multi-dataset/xtts_v2"
device = "cuda" if torch.cuda.is_available() else "cpu"
tts_model = None

def load_model():
    global tts_model
    print("=" * 60)
    print(f"Loading Coqui TTS ({MODEL_NAME}) on {device}...")
    print("=" * 60)
    
    try:
        # RTX 5080 specific optimizations
        if torch.cuda.is_available():
            print(f"CUDA version: {torch.version.cuda}")
            print(f"GPU: {torch.cuda.get_device_name(0)}")
            
            # Set CUDA device explicitly for RTX 5080
            torch.cuda.set_device(0)
            print(f"Using CUDA device: {torch.cuda.get_device_name(0)}")
            
            # Enable CUDA optimizations for RTX 5080
            torch.backends.cudnn.benchmark = True
            torch.backends.cudnn.allow_tf32 = True
            torch.backends.cuda.matmul.allow_tf32 = True
        
        # Initialize TTS with the model
        # gpu=True will move it to CUDA device
        tts_model = TTS(MODEL_NAME).to(device)
        print("✅ XTTS v2 loaded successfully on RTX 5080!")
        
        # Verify model is on GPU
        if hasattr(tts_model, 'device'):
            print(f"Model device: {tts_model.device}")
        
    except Exception as e:
        print(f"❌ Error loading XTTS v2: {e}")
        import traceback
        traceback.print_exc()

# Load model at startup
load_model()

@app.route('/health', methods=['GET'])
def health():
    return {
        "status": "ok" if tts_model else "error",
        "engine": "coqui-xtts-v2",
        "device": device,
        "cuda_available": torch.cuda.is_available(),
        "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "N/A"
    }

@app.route('/tts', methods=['POST'])
def synthesize():
    """
    Synthesize speech using XTTS v2
    Requires 'text' and optionally 'speaker_wav' for cloning
    """
    global tts_model
    try:
        if not tts_model:
            return {"error": "Model not loaded"}, 500

        data = request.json
        text = data.get("text")
        # XTTS requires a speaker reference audio file for voice cloning
        # We can use a default provided by the model or one passed in
        speaker_wav = data.get("speaker_wav", "speaker.wav") 
        language = data.get("language", "en")

        if not text:
            return {"error": "No text provided"}, 400

        # RTX 5080 optimized speaker handling
        # Create a default speaker reference if none provided
        if not speaker_wav or not os.path.exists(speaker_wav):
            # Create a default speaker reference file if it doesn't exist
            default_speaker_path = "/app/default_speaker.wav"
            if not os.path.exists(default_speaker_path):
                # Generate a simple reference audio file
                import scipy.io.wavfile as wavfile
                sample_rate = 22050
                duration = 1.0  # 1 second of silence
                audio_data = np.zeros(int(sample_rate * duration), dtype=np.int16)
                wavfile.write(default_speaker_path, sample_rate, audio_data)
                print(f"Created default speaker reference at {default_speaker_path}")
            speaker_wav = default_speaker_path
        
        print(f"🎤 Synthesizing: {text[:50]}... (speaker: {speaker_wav})")
        
        # Output to a temporary file then read back (TTS API often writes to file)
        output_path = "output.wav"
        
        # XTTS synthesis with RTX 5080 optimizations
        # Ensure we're using the GPU for synthesis
        if torch.cuda.is_available():
            # Move model to GPU if not already there
            tts_model = tts_model.to('cuda')
            print("Using GPU for XTTS synthesis")
        
        tts_model.tts_to_file(
            text=text, 
            file_path=output_path,
            speaker_wav=speaker_wav,
            language=language
        )
        
        with open(output_path, "rb") as f:
            audio_data = f.read()
            
        return Response(audio_data, mimetype="audio/wav")

    except Exception as e:
        print(f"❌ Synthesis Error: {e}")
        return {"error": str(e)}, 500

if __name__ == '__main__':
    print(f"🚀 Coqui TTS Server running on port 5503")
    app.run(host='0.0.0.0', port=5503)
