FROM mcr.microsoft.com/playwright/python:v1.49.0-jammy

ENV PYTHONUNBUFFERED=1 \
    TZ=America/Sao_Paulo \
    STATS_FILE=/data/stats.json \
    DAILY_TARGET=1000 \
    PORT=8080

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY fill_penguin_form.py stats.py dashboard.py run.py ./

RUN mkdir -p /data
VOLUME ["/data"]

EXPOSE 8080
CMD ["python", "-u", "run.py"]
