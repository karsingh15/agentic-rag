# Use official Python dev container image
FROM mcr.microsoft.com/devcontainers/python:3.11

# Install uv
RUN pip install uv

# Copy project files
WORKDIR /workspace
COPY . /workspace

# Install dependencies from pyproject.toml using uv
RUN uv pip install .

# Expose FastAPI, Redis, MongoDB ports
EXPOSE 8000 6379 27017
