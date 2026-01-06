FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port (Koyeb will set this via PORT env var)
EXPOSE 8000

# Run with Gunicorn using gevent workers for async I/O (handles 1000+ concurrent connections)
CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:8000", "--worker-class", "gevent", "--workers", "1", "--worker-connections", "1000", "--timeout", "120", "--access-logfile", "-", "--error-logfile", "-"]
