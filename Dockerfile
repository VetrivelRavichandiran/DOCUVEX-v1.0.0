# syntax=docker/dockerfile:1

# ---- Build frontend ----
FROM node:20-alpine AS web-build
WORKDIR /app/docuvex-web
COPY docuvex-web/package*.json ./
RUN npm ci
COPY docuvex-web/ ./
RUN npm run build

# ---- Build backend ----
FROM python:3.12-slim AS api-build
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*
COPY docuvex-core/ ./docuvex-core/
COPY docuvex-api/ ./docuvex-api/
RUN pip install --no-cache-dir -e ./docuvex-core -e ./docuvex-api[all]

# ---- Runtime ----
FROM python:3.12-slim
WORKDIR /app

# Install runtime deps for binary formats
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=api-build /usr/local/lib/python3.12/site-packages/ /usr/local/lib/python3.12/site-packages/
COPY --from=api-build /usr/local/bin/ /usr/local/bin/
COPY --from=web-build /app/docuvex-web/dist/ ./web/
COPY docuvex-api/ ./docuvex-api/

ENV PYTHONUNBUFFERED=1 \
    DOCUVEX_UPLOAD_DIR=/app/uploads \
    DOCUVEX_OUTPUT_DIR=/app/outputs \
    DOCUVEX_HOST=0.0.0.0 \
    DOCUVEX_PORT=8000

RUN mkdir -p /app/uploads /app/outputs

EXPOSE 8000

CMD ["sh", "-c", "uvicorn docuvex_api:app --host ${DOCUVEX_HOST} --port ${DOCUVEX_PORT} --workers 2"]
