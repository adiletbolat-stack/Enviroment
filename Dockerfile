# Reproducible environment for: participant-level bootstrap
# CPU-only (no CUDA needed). Python 3.11.9 and OS pinned via the base image tag.
FROM python:3.11.9-slim-bookworm

# Deterministic, quiet Python runtime behaviour
ENV PYTHONHASHSEED=42 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TZ=UTC

# Keep the image small even on copy-based Docker storage drivers.
WORKDIR /workspace
COPY . /workspace
RUN --mount=type=secret,id=ca_bundle \
    set -eu; \
    if [ -f /run/secrets/ca_bundle ]; then export PIP_CERT=/run/secrets/ca_bundle; fi; \
    useradd --create-home --shell /bin/bash --uid 1000 researcher; \
    mkdir -p data/raw results; \
    cp data/sample/test_run.jsonl data/raw/test_run.jsonl; \
    chown -R researcher:researcher /workspace; \
    pip install --no-cache-dir -r requirements.txt; \
    pip check

# Switch to unprivileged researcher user
USER researcher

# JupyterLab default port
EXPOSE 8888

# Default entrypoint starts JupyterLab without root privileges.
# Can be overridden via CLI, e.g.:
# docker run --rm e2-audit python scripts/reproduce.py quick
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--notebook-dir=/workspace"]
