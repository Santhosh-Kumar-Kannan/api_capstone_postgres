FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install dependencies first so this layer is cached until requirements.txt changes.
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Run as an unprivileged user. The container stores nothing itself: the data
# lives in PostgreSQL, which it reaches through DATABASE_URL.
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"

# Seed (does nothing if the database already has data), then start the server.
CMD ["sh", "-c", "python -m app.seed && exec fastapi run app/main.py --port 8000"]
