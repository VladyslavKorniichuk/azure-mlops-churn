FROM python:3.13-slim

# Disable .pyc files, enable real-time logging, and disable pip cache
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install dependencies first to leverage Docker layer caching
COPY requirements.txt .
RUN pip install -r requirements.txt

# Switch to a non-root user for security
RUN useradd -m appuser
USER appuser

# Copy files with proper ownership to avoid layer duplication from 
COPY --chown=appuser:appuser app/ ./app/
COPY --chown=appuser:appuser model_pipeline/model.joblib ./model_pipeline/

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]