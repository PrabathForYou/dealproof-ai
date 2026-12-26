# syntax=docker/dockerfile:1

FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY pyproject.toml README.md ./
COPY src/ ./src/

RUN pip install --upgrade pip \
    && pip install .


FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    DEALPROOF_DATA_DIR="/data/raw"

RUN groupadd --gid 10001 dealproof \
    && useradd --uid 10001 --gid dealproof --create-home --shell /usr/sbin/nologin dealproof

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
COPY --chown=dealproof:dealproof configs/ ./configs/
COPY --chown=dealproof:dealproof scripts/ ./scripts/

RUN mkdir -p /app/data/processed /app/artifacts /data/raw \
    && chown -R dealproof:dealproof /app/data /app/artifacts /data

USER dealproof

CMD ["python", "-m", "dealproof.scripts.ingest_data", "--help"]
