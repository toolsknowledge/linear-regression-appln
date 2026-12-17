
# Use Python 3.12.7 as base image
FROM python:3.12.7-slim

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY linear.py .
COPY data.csv .

# Application port
EXPOSE 8010

# Start FastAPI application
CMD ["uvicorn", "linear:app", "--host", "0.0.0.0", "--port", "8010"]
