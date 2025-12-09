FROM nvidia/cuda:12.4-devel-ubuntu22.04

WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y \
    python3-pip \
    ffmpeg \
    git \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies
RUN pip install --upgrade pip

# Core ML/video
RUN pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124

# HunyuanVideo-1.5 repo (true clone)
RUN git clone https://github.com/Tencent-Hunyuan/HunyuanVideo-1.5.git
RUN pip install -r HunyuanVideo-1.5/requirements.txt

# vLLM for Hunyuan-Large
RUN pip install vllm==0.8.5

# Azure services
RUN pip install \
    azure-cognitiveservices-speech \
    azure-ai-contentsafety \
    msal \
    pydantic \
    requests

# Stable Diffusion (fallback primer gen)
RUN pip install diffusers transformers

# Copy application code
COPY work /work
COPY ashe_scroll.json /data/ashe_scroll.json

# Create primer directory + fallback base64 embed
# (Full base64 would go here; for now, generation via generate_primer.py)
RUN mkdir -p /data/primer /data/review /output/eternal && \
    echo "Primer directory ready" && \
    python /work/generate_primer.py || echo "⚠️  Primer gen skipped (no GPU in build context)"

# vLLM startup command
CMD ["python", "/work/launch_local.py", "--loop", "forever", "--beats", "1"]
