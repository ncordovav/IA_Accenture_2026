FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    CHROMA_PERSIST_DIR=/app/data/indice-servicios

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY servicio/ servicio/
COPY interfaz/main.py interfaz/main.py

RUN useradd --create-home --uid 10001 app \
    && mkdir -p /app/data/indice-servicios \
    && chown -R app:app /app

EXPOSE 8000

USER app

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/salud', timeout=2).read()"


CMD ["uvicorn", "interfaz.main:app", "--host", "0.0.0.0", "--port", "8000"]
