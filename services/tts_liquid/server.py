from flask import Flask, request, Response
import torch
from liquid_audio import LFM2AudioModel, LFM2AudioProcessor, ChatState
import numpy as np
import io
import os
import wave

app = Flask(__name__)

# Configuration
MODEL_ID = "LiquidAI/LFM2.5-Audio-1.5B"
device = "cuda" if torch.cuda.is_available() else "cpu"

print("=" * 60)
print(f"Initializing Liquid TTS Service (LFM 2.5) on {device}")
print("=" * 60)

# Load Model & Processor
try:
    print(f"Loading processor: {MODEL_ID}...")
    audio_processor = LFM2AudioProcessor.from_pretrained(MODEL_ID)
    
    print(f"Loading model: {MODEL_ID}...")
    audio_model = LFM2AudioModel.from_pretrained(MODEL_ID).to(device).eval()
    print("✅ Model loaded successfully!")
    
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        print(f"Torch Version: {torch.__version__}")
        print(f"CUDA Version: {torch.version.cuda}")

except Exception as e:
    print(f"❌ Critical Error loading model: {e}")
    import traceback
    traceback.print_exc()
    audio_model = None
    audio_processor = None

@app.route('/health', methods=['GET'])
def health():
    return {
        "status": "ok" if audio_model else "error",
        "engine": "liquid-lfm-2.5",
        "device": device,
        "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "N/A"
    }

@app.route('/tts', methods=['POST'])
def synthesize():
    """
    Generate speech using Liquid LFM 2.5
    """
    if not audio_model:
        return {"error": "Model not loaded"}, 500

    try:
        data = request.json
        text = data.get("text")
        
        # Liquid specific params
        voice_prompt = data.get("voice_prompt", "Use a clear, professional US female voice.")
        temperature = data.get("temperature", 0.8)
        top_k = data.get("top_k", 64)

        if not text:
            return {"error": "No text provided"}, 400

        print(f"🎤 Synthesizing: {text[:50]}...")

        # Setup Chat State
        chat = ChatState(audio_processor)
        
        # System turn (Define voice/persona)
        system_msg = f"Perform TTS. {voice_prompt}"
        chat.new_turn("system")
        chat.add_text(system_msg)
        chat.end_turn()

        # User turn (Input text)
        chat.new_turn("user")
        chat.add_text(text.strip())
        chat.end_turn()

        # Assistant turn (Generation)
        chat.new_turn("assistant")
        
        audio_tokens = []
        
        # Generate tokens
        with torch.no_grad():
            for t in audio_model.generate_sequential(
                **chat, 
                max_new_tokens=1024, 
                audio_temperature=temperature, 
                audio_top_k=top_k
            ):
                if t.numel() > 1:
                    audio_tokens.append(t)
        
        if not audio_tokens:
            return {"error": "No audio generated"}, 500

        # Decode audio tokens to waveform
        codes = torch.stack(audio_tokens[:-1], dim=1).unsqueeze(0).to(device)
        # Decode using the processor's mimi codec
        wf = audio_processor.decode(codes).cpu().squeeze(0)
        
        # Convert to int16 WAV format
        audio_np = wf.numpy()
        sample_rate = 24000  # Liquid LFM usually 24kHz
        
        # Normalize and scale to int16
        audio_np = np.clip(audio_np, -1, 1)
        audio_int16 = (audio_np * 32767).astype(np.int16)
        
        # Write to bytes buffer
        buffer = io.BytesIO()
        with wave.open(buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 2 bytes (16 bit)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(audio_int16.tobytes())
            
        buffer.seek(0)
        return Response(buffer.read(), mimetype="audio/wav")

    except Exception as e:
        print(f"❌ Synthesis Error: {e}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}, 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5504))
    print(f"🚀 Liquid TTS Server running on port {port}")
    app.run(host='0.0.0.0', port=port)
