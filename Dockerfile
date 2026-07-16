# Use an official lightweight Python runtime
FROM python:3.12-slim

# Set system environment execution locks
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8000

# Set target workspace container pathing 
WORKDIR /app

# Install system dependencies needed for network handshakes
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies framework matrix
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application layers into workspace image
COPY . /app

# Expose network ingress port mappings
EXPOSE 8000

# Execute server initialization thread sequence
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]