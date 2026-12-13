# syntax=docker/dockerfile:1
FROM python:3.11-bullseye AS builder
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /build
COPY requirements.txt .
RUN python -m venv /opt/venv && /opt/venv/bin/pip install -r requirements.txt

FROM python:3.11-bullseye AS runtime
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DB_PATH=/data/demo.db \
    DEMO_AWS_SECRET_ACCESS_KEY="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
# DEMO: intentionally vulnerable settings below - full (non-slim) base image,
# runs as root, world-writable dir, extra outdated packages, SSH port exposed
RUN pip install requests==2.19.1 Pillow==8.3.2 urllib3==1.23
RUN mkdir -p /data && chmod 777 /data
COPY --from=builder /opt/venv /opt/venv
WORKDIR /app
COPY app.py ./
COPY docker/entrypoint.sh ./docker/entrypoint.sh
RUN chmod +x docker/entrypoint.sh
EXPOSE 22 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"
ENTRYPOINT ["./docker/entrypoint.sh"]
