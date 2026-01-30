FROM nvidia/cuda:12.8.0-base-ubuntu22.04

WORKDIR /app

# Install Python and system dependencies
RUN apt-get update && apt-get install -y \
    python3.11 \
    python3.11-dev \
    python3-pip \
    build-essential \
    git \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Set Python 3.11 as default
RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.11 1

# Install Piper TTS with ONNX Runtime GPU support for RTX 5080
# Using specific versions compatible with CUDA 12.8
RUN pip install --no-cache-dir \
    piper-tts==1.0.0 \
    onnxruntime-gpu==1.18.0 \
    flask==3.0.0 \
    requests==2.31.0 \
    numpy==1.26.0

# Set environment variables for CUDA
ENV NVIDIA_VISIBLE_DEVICES=all
ENV NVIDIA_DRIVER_CAPABILITIES=compute,utility

# Copy server code
COPY server.py .

EXPOSE 5501

CMD ["python", "server.py"]
