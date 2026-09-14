FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

WORKDIR /app/services/media-intelligence
ENV PYTHONPATH=/app

CMD ["uvicorn", "media_intelligence.main:app", "--host", "0.0.0.0", "--port", "8003"]
