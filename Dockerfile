FROM mcr.microsoft.com/playwright/python:v1.49.0-jammy

ENV PYTHONUNBUFFERED=1 \
    TZ=America/Sao_Paulo \
    STATS_FILE=/data/stats.json \
    DAILY_TARGET=1000 \
    PORT=8080

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# GIT_SHA muda a cada commit (Easypanel passa --build-arg GIT_SHA=<sha>),
# quebrando o cache do COPY abaixo pra sempre copiar o codigo novo.
ARG GIT_SHA=dev
RUN echo "build $GIT_SHA"
COPY fill_penguin_form.py stats.py dashboard.py run.py ./

RUN mkdir -p /data
VOLUME ["/data"]

EXPOSE 8080
CMD ["python", "-u", "run.py"]
