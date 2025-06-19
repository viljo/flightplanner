# Use python as the base image
FROM python:3.11-slim-bookworm

# Set environment variables to make installations non-interactive
ENV DEBIAN_FRONTEND=noninteractive

# Update package lists and install required dependencies
RUN apt-get update && apt-get install -y \
    bc \
    curl \
    jq \
    python3-pip \
    python3-qgis \
    pyqt5-dev-tools \
    python3-pytest \
    python3-pytest-cov \
    python3-pytestqt \
    python3-mock \
    python3-dotenv \
    python3-lxml \
    libxml2-utils \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set Python 3 as the default
RUN ln -s /usr/bin/python3 /usr/bin/python

# Verify installations
RUN python3 --version && pytest --version

# Set working directory
WORKDIR /app

# Default command
CMD ["python3"]