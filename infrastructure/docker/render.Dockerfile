# Clip renderer: ffmpeg with libass (burned-in ASS captions) and fonts.
# Consumes the `render` queue (task render.clips -> media_service.run_repurposing_job ->
# clip_renderer.render_clip), so long renders never block analysis jobs.
#   docker build -f infrastructure/docker/render.Dockerfile -t creatorpilot-render .
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg libass9 fonts-dejavu-core fonts-noto-core libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/* \
    && ffmpeg -hide_banner -filters | grep -q " ass "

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

CMD ["celery", "-A", "app.workers.celery_app:celery_app", "worker", "--loglevel=INFO", "--queues=render", "--concurrency=1"]
