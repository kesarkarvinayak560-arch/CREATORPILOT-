# CreatorPilot API. Build from the repository root:
#   docker build -f infrastructure/docker/backend.Dockerfile -t creatorpilot-api .
FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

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

RUN useradd --create-home --uid 10001 app \
    && mkdir -p /app/var/data /app/var/models \
    && chown -R app:app /app/var
USER app

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
