# Use python as the base image
#FROM python:3.13-slim-trixie
FROM python:3.11-slim-bookworm

# Set environment variables to make installations non-interactive
ENV DEBIAN_FRONTEND=noninteractive

ENV VIRTUAL_ENV=/opt/venv

# Update package lists and install required dependencies
RUN apt-get update && apt-get install -y \
    bc \
    curl \
    jq \
    zip \
    sed \
    python-is-python3 \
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

RUN python -m venv $VIRTUAL_ENV
ENV PATH="$VIRTUAL_ENV/bin:$PATH"
RUN pip install setuptools pb_tool

# Verify installations
RUN python --version && pytest --version && pb_tool version

# Set working directory
WORKDIR /app

# Default command
CMD ["python3"]