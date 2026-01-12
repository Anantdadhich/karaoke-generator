FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    redis-server \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create storage directories
RUN mkdir -p storage/temp storage/output

# Expose ports
EXPOSE 8501 6379

# Start Redis and the application
CMD redis-server --daemonize yes && streamlit run app.py --server.port 8501 --server.address 0.0.0.0
