FROM ghcr.io/astral-sh/uv:0.11.32 AS uv

FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/srv/.venv/bin:$PATH"
WORKDIR /srv
COPY pyproject.toml uv.lock ./
RUN --mount=from=uv,source=/uv,target=/bin/uv uv sync --locked --no-dev --no-cache
COPY app app
COPY entrypoint.sh .
USER nobody
CMD ["./entrypoint.sh"]
