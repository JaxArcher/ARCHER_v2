"""
Chatterbox Turbo Testing Server
"""
from flask import Flask, request, Response
import io
import wave
import torch
import numpy as np

app = Flask(__name__)

model = None
device = "cuda" if torch.cuda.is_available() else "cpu"

def load_model():
    global model
    print(f"Loading Chatterbox Turbo on {device}...")
    try:
        # Import based on assumed package structure from source
        from chatterbox import Chatterbox
        
        # Attempt to load the Turbo model specifically
        # Required verification of exact API call for Turbo
        model = Chatterbox.from_pretrained("turbo", device=device)
        print("✅ Chatterbox Turbo loaded!")
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        import traceback
        traceback.print_exc()

load_model()

@app.route('/health', methods=['GET'])
def health():
    return {
        "status": "ok" if model else "error",
        "device": device,
        "cuda": torch.version.cuda if torch.cuda.is_available() else "N/A"
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5502)
