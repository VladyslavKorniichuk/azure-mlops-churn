FROM python:3.13-slim

LABEL maintainer="Vladyslav Korniichuk" \
      description="Telco Customer Churn Prediction API" \
      version="1.0.0"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8000

WORKDIR /app

# Create non-root user 
RUN useradd -m -s /bin/false appuser

# Install dependencies first to leverage Docker layer caching
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Copy application code and model with proper ownership
COPY --chown=appuser:appuser app/ ./app/
COPY --chown=appuser:appuser model_pipeline/model.joblib ./model_pipeline/

USER appuser

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=3)" || exit 1
       
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]