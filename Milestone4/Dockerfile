FROM python:3.11-slim AS cpu
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HF_HOME=/hf_cache
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 tzdata && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir torch==2.5.1 --index-url https://download.pytorch.org/whl/cpu && pip install --no-cache-dir -r requirements.txt
RUN useradd -m -u 10001 app && mkdir -p /data /hf_cache && chown -R app:app /data /hf_cache /app
COPY --chown=app:app . .
RUN chmod +x entrypoint.sh
USER app
EXPOSE 8000
ENTRYPOINT ["/app/entrypoint.sh"]
FROM nvidia/cuda:12.4.1-runtime-ubuntu22.04 AS gpu
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HF_HOME=/hf_cache
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pip libgomp1 tzdata && rm -rf /var/lib/apt/lists/* && ln -s /usr/bin/python3 /usr/local/bin/python
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt bitsandbytes==0.45.1
RUN useradd -m -u 10001 app && mkdir -p /data /hf_cache && chown -R app:app /data /hf_cache /app
COPY --chown=app:app . .
RUN chmod +x entrypoint.sh
USER app
EXPOSE 8000
ENTRYPOINT ["/app/entrypoint.sh"]
