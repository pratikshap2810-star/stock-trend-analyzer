
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

WORKDIR /app

# Create directories for persistent data and trained models
RUN mkdir -p /app/data /app/trained_models

# Install Python dependencies first for build caching
COPY requirements.txt .
RUN python -m pip install --upgrade pip \
    && python -m pip install -r requirements.txt

# Copy the backend source code
COPY . .

# Default runtime configuration
ENV DATABASE_URL=sqlite:////app/data/stock_analyzer.db
ENV MODEL_DIR=/app/trained_models

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
