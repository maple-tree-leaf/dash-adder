# Use a slim Python 3.11 base image
FROM python:3.11-slim

# Set working directory inside the container
WORKDIR /app

# Copy and install dependencies first (layer caching optimization)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the app code
COPY app.py .

# Expose the port Dash runs on
EXPOSE 8050

# Run with gunicorn for production multi-user support
# --workers=4  → 4 parallel workers, handles multiple users simultaneously
# --threads=2  → 2 threads per worker for extra concurrency
# --timeout=120 → allow 2 min before killing a stuck worker
CMD ["gunicorn", "--workers=4", "--threads=2", "--timeout=120", "--bind=0.0.0.0:8050", "app:server"]
