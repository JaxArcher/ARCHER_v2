import os
import sys
import torch

print("="*50)
print("Coqui TTS Verification Script")
print("="*50)

# Check Env
tos = os.environ.get('COQUI_TOS_AGREED')
print(f"COQUI_TOS_AGREED: {tos}")

# Check CUDA
print(f"Torch Version: {torch.__version__}")
print(f"CUDA Available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"CUDA Device: {torch.cuda.get_device_name(0)}")

# Check TTS
try:
    from TTS.api import TTS
    print("TTS API imported successfully")
except ImportError as e:
    print(f"❌ Failed to import TTS: {e}")
    sys.exit(1)

# Load Model
print("\nAttempting to load XTTS v2 model on CUDA...")
try:
    model_name = "tts_models/multilingual/multi-dataset/xtts_v2"
    tts = TTS(model_name).to("cuda")
    print("\n✅ Model loaded successfully!")
except Exception as e:
    print(f"\n❌ Error loading model: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
