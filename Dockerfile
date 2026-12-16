FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev --no-install-project

ENV PATH="/app/.venv/bin:$PATH"

COPY main.py ./

EXPOSE 8000

# Start the API, listening on all network interfaces
CMD ["fastapi", "run", "main.py", "--host", "0.0.0.0", "--port", "8000"]