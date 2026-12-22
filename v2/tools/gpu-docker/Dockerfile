# A workplace with a video card for ktrain v2: PyTorch, ffmpeg and Claude Code in Remote Control mode.
# It sees nothing of the computer but the card: no folders are shared, everything lives in the volume "ktrain-gpu".
#   docker build -t ktrain-gpu "https://github.com/viktordrukker/ktrain.git#v2:v2/tools/gpu-docker"
#   docker run -it --name ktrain-gpu --gpus all --shm-size 8g -v ktrain-gpu:/home/gpu ktrain-gpu
FROM python:3.12-slim-bookworm
ARG LIGHT=0
RUN apt-get update && apt-get install -y --no-install-recommends git openssh-client curl ca-certificates ffmpeg libsndfile1 libgl1 libglib2.0-0 procps less jq \
 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /opt/requirements.txt
RUN python -m venv /opt/venv && if [ "$LIGHT" = 0 ]; then \
      /opt/venv/bin/pip install --no-cache-dir torch==2.14.1 torchvision torchaudio --index-url https://download.pytorch.org/whl/cu126 \
   && /opt/venv/bin/pip install --no-cache-dir -r /opt/requirements.txt; fi
RUN useradd -m -s /bin/bash gpu && chown -R gpu /opt/venv
COPY start.sh /usr/local/bin/start
RUN chmod 755 /usr/local/bin/start
USER gpu
ENV PATH=/opt/venv/bin:/home/gpu/.local/bin:/usr/local/bin:/usr/bin:/bin HF_HOME=/home/gpu/models PYTHONUTF8=1
RUN curl -fsSL https://claude.ai/install.sh | bash
WORKDIR /home/gpu
CMD ["start"]
