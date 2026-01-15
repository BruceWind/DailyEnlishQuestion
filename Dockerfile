# Use Python 3.11 slim image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY mywords.csv .

# Set environment variable (user should override this or use docker run -e)
ENV OPENAI_API_KEY=""

# Run the application
CMD ["python", "app.py"]
