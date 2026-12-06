# Celery worker (default queue) and beat. Same code as the API image.
#   docker build -f infrastructure/docker/worker.Dockerfile -t creatorpilot-worker .
# Run beat separately with: celery -A app.workers.celery_app:celery_app beat
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY backend/requirements.txt backend/requirements.txt
RUN pip install -r backend/requirements.txt

COPY pyproject.toml README.md ./
COPY backend ./backend
COPY shared ./shared
COPY llm_gateway ./llm_gateway
COPY data-platform ./data-platform
COPY ai-engine ./ai-engine
COPY intelligence ./intelligence
COPY recommendation-engine ./recommendation-engine
COPY ml-engine ./ml-engine
RUN pip install --no-deps -e .

RUN useradd --create-home --uid 10001 app && mkdir -p /app/var && chown -R app:app /app/var
USER app
WORKDIR /app/backend

CMD ["celery", "-A", "app.workers.celery_app:celery_app", "worker", "--loglevel=INFO", "--queues=default", "--concurrency=2"]
