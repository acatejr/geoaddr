FROM ghcr.io/astral-sh/uv:python3.15-trixie-slim

# Keep the virtual environment and caches out of the bind-mounted source, so they
# don't clash with the host's own .venv.
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    RUFF_CACHE_DIR=/tmp/ruff \
    PYTEST_ADDOPTS="-o cache_dir=/tmp/pytest" \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# Dependencies only; the source is mounted at run time.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project

# Sync again at startup to install the package and pick up dependency changes, then
# stay up (even if that fails) so commands can be run with "docker compose exec app".
CMD ["sh", "-c", "uv sync; exec sleep infinity"]
