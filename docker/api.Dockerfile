# syntax=docker/dockerfile:1
# API image (FastAPI + Uvicorn). Multi-stage: the builder resolves dependencies into an
# in-project venv; the runtime carries only that venv + the app, and runs as non-root (Doc 04 §2.3).
# Base image pinned for reproducibility (R4).

# ── builder ───────────────────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

ENV POETRY_VERSION=1.8.4 \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app
RUN pip install "poetry==${POETRY_VERSION}"

# Dependency manifest first, so the (slow) install layer caches across app-code changes.
# poetry.lock is optional in the context: committed → reproducible install; absent →
# poetry resolves and creates it, so the image still "builds from a clean clone" (Doc 04 §5).
COPY pyproject.toml poetry.lock* ./
RUN poetry install --only main --no-root

# App code last. Not pip-installed: WORKDIR is /app so the `app` package imports directly.
COPY app ./app

# ── runtime ───────────────────────────────────────────────────────────────────
FROM python:3.12-slim AS runtime

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app
RUN useradd --create-home --uid 1000 appuser

COPY --from=builder /app/.venv /app/.venv
COPY app ./app

USER appuser
EXPOSE 8000

# `app.api.main:app` lands in Phase 10; until then the container exits at runtime (acceptable,
# Doc 04 §2.3). The image itself builds and is the target of `make test`/CI.
CMD ["uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
