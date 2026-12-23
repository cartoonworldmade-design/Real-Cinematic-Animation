FROM python:3.11-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg libcairo2 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir cairocffi==1.7.1 Pillow==11.3.0 numpy==2.2.6
RUN python -c "import cairocffi, PIL, numpy" && ffmpeg -version
WORKDIR /workspace
