FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr espeak-ng ffmpeg curl && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.lock ./
RUN pip install --no-cache-dir -r requirements.lock
COPY services ./services
COPY data ./data
RUN useradd --create-home --uid 1000 app && mkdir -p /app/runtime /app/models && chown -R app:app /app
USER app
ENV DATA_DIR=/app/data/kisanvaani-data-pack RUNTIME_DIR=/app/runtime STATE_DB=/app/runtime/state.db MODEL_CACHE=/app/models HF_HOME=/app/models/hf
CMD ["uvicorn", "services.gateway:app", "--host", "0.0.0.0", "--port", "8000"]
