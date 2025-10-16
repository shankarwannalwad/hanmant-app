# Base image
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Copy files
COPY requirements.txt .
COPY hanmant_new_app.py .

# Add link to your GitHub repo
LABEL org.opencontainers.image.source="https://github.com/shankarwannalwad/hanmant-app"

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Expose port
EXPOSE 5000

# Start Flask
CMD ["python", "hanmant_new_app.py"]
