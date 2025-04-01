# Use Debian 12 as the base image
FROM debian:bookworm

# Set environment variables to make installations non-interactive
ENV DEBIAN_FRONTEND=noninteractive

# Update package lists and install required dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-qgis \
    python3-pytest \
    python3-pytest-cov \
    python3-pytestqt \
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