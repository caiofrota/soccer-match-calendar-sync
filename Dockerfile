FROM ghcr.io/astral-sh/uv:0.12.3 AS uv

FROM python:3.11-slim-trixie AS dependencies
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache

FROM python:3.11-slim-trixie
LABEL org.opencontainers.image.source="https://github.com/caiofrota/soccer-match-calendar-sync"
RUN groupadd --gid 10001 app \
  && useradd --uid 10001 --gid 10001 --no-create-home --home-dir /nonexistent \
    --shell /usr/sbin/nologin app
WORKDIR /app
COPY --from=dependencies /app/.venv /app/.venv
COPY match_sync.py sportscore_client.py targets.json ./
ENV PATH="/app/.venv/bin:$PATH" HOME=/tmp PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 10001:10001
ENTRYPOINT ["python", "/app/match_sync.py"]
CMD ["sync-all"]
