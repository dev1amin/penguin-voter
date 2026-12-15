FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    TZ=America/Sao_Paulo \
    STATS_FILE=/data/stats.json \
    DAILY_TARGET=1000 \
    PORT=8080

WORKDIR /app

RUN apt-get update \
 && apt-get install -y --no-install-recommends tzdata ca-certificates \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && python -m playwright install --with-deps chromium

COPY fill_penguin_form.py stats.py dashboard.py run.py ./

RUN mkdir -p /data
VOLUME ["/data"]

EXPOSE 8080
CMD ["python", "-u", "run.py"]
