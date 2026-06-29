FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml README.md ./
COPY app ./app
COPY scripts ./scripts

RUN uv pip install --system .

EXPOSE 8000

CMD ["python", "scripts/run_local.py"]
