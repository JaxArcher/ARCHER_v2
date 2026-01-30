FROM nvidia/cuda:12.8.0-base-ubuntu22.04

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV NVIDIA_VISIBLE_DEVICES=all
ENV NVIDIA_DRIVER_CAPABILITIES=compute,utility

# Install system dependencies and Python 3.12
RUN apt-get update && apt-get install -y \
    software-properties-common \
    git \
    wget \
    curl \
    libsndfile1 \
    ffmpeg \
    && add-apt-repository ppa:deadsnakes/ppa \
    && apt-get update \
    && apt-get install -y \
    python3.12 \
    python3.12-dev \
    python3.12-venv \
    && curl -sS https://bootstrap.pypa.io/get-pip.py | python3.12 \
    && rm -rf /var/lib/apt/lists/*

# Set Python 3.12 as default
RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.12 1 \
    && update-alternatives --install /usr/bin/python python /usr/bin/python3.12 1

# Install PyTorch Nightly (cu130) for RTX 5080 as per LiquidAI repo spec
RUN pip install --no-cache-dir \
    --pre torch torchvision torchaudio \
    --index-url https://download.pytorch.org/whl/nightly/cu130

# Install Liquid Audio and verified dependencies
# Pinning transformers to the specific commit used in the repo to avoid incompatibilities
RUN pip install --no-cache-dir \
    "liquid-audio" \
    "liquid-audio[demo]" \
    "git+https://github.com/huggingface/transformers.git@3c2517727ce28a30f5044e01663ee204deb1cdbe" \
    flask==3.0.0 \
    requests==2.31.0 \
    numpy==1.26.4 \
    pillow \
    accelerate \
    librosa \
    soundfile

WORKDIR /app

# Copy server code
COPY server.py .

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:5504/health || exit 1

CMD ["python", "server.py"]
