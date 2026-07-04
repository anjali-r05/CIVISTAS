# Use official lightweight Python base image
FROM python:3.12-slim

# Set environment system variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8000
ENV ENV=production

# Set container working directory
WORKDIR /app

# Install runtime utilities
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Expose port dynamically (metadata indication)
EXPOSE 8000

# Execute server using shell form to resolve PORT environment variable
CMD exec uvicorn app:app --host 0.0.0.0 --port $PORT
