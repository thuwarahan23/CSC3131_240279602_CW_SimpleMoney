FROM python:3.12-slim

# Apply the latest OS security patches that the base image hasn't picked up yet
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev --no-install-project

ENV PATH="/app/.venv/bin:$PATH"

COPY main.py alembic.ini ./
COPY migrations ./migrations

EXPOSE 8000

# Start the API, listening on all network interfaces
CMD ["fastapi", "run", "main.py", "--host", "0.0.0.0", "--port", "8000"]