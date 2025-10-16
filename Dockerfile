# Use official lightweight Python image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Copy app files to container
COPY . /app

# Install Flask
RUN pip install --no-cache-dir flask

# Expose port 8080
EXPOSE 8080

# Run the application
CMD ["python", "hanmant.py"]