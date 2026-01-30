"""
TTS Engine Configuration.
"""

# Available TTS engines:
# - docker_api: Coqui TTS Docker container with RTX 5080 optimizations (RECOMMENDED)
# - piper: Fast, high-quality local TTS (requires model setup)
# - bark: Most natural, slower, supports emotion
# - coqui: Good quality, many voice options (XTTS v2)
# - chattts: Modern neural# TTS Configuration
TTS_ENGINE = "docker_api"  # Options: "pyttsx3", "chatterbox", "browser", "docker_api"

# URL for the Dockerized TTS service
# Port 5501: Piper TTS (Stable, Fast, GPU)
# Port 5503: Coqui TTS (XTTS v2) - Legacy/Unstable
# Port 5504: Liquid TTS (LFM 2.5) - Native RTX 5080 Support
DOCKER_TTS_URL = "http://localhost:5504/tts"  # Coqui TTS container (XTTS v2)

# Optional: specify voice model (not needed for docker_api)
# TTS_VOICE_MODEL = "en_US-lessac-medium"  # For Piper
# TTS_VOICE_MODEL = "v2/en_speaker_6"  # For Bark
# TTS_VOICE_MODEL = "tts_models/en/vctk/vits"  # For Coqui
