# syntax=docker/dockerfile:1
# UI image (Streamlit). Same multi-stage / non-root pattern as api.Dockerfile (Doc 04 §2.4).
# The UI talks to the API over HTTP only (API_BASE_URL) — it imports no app internals.

# ── builder ───────────────────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

ENV POETRY_VERSION=2.4.1 \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app
RUN pip install "poetry==${POETRY_VERSION}"

COPY pyproject.toml poetry.lock* ./
RUN poetry install --only main --no-root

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
EXPOSE 8501

# `app/ui/main.py` lands in Phase 11; until then the container exits at runtime (acceptable,
# Doc 04 §2.4). The image builds from the current skeleton.
CMD ["streamlit", "run", "app/ui/main.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
