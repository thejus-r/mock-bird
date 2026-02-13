FROM python:3.14-slim

WORKDIR /app

# Install UV and build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

RUN pip install uv

# Copy workspace configuration files from project root
COPY pyproject.toml uv.lock ./

# Copy all packages (messaging, storage)
COPY packages/ ./packages/

# Copy API app (but NOT TTS since it requires Mac/MLX)
COPY apps/api/ ./apps/api/

# Install dependencies using UV (workspace-aware, only API and its deps)
RUN uv sync --frozen

# Install the API package in editable mode
RUN uv pip install -e ./apps/api

# Set PYTHONPATH
ENV PYTHONPATH=/app/apps/api/app

# Expose port
EXPOSE 5000

# Run from workspace root with correct module path
WORKDIR /app
CMD ["uv", "run", "--package", "api", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5000", "--reload"]
