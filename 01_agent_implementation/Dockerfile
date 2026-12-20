FROM python:3.13-slim

RUN useradd --create-home --uid 1000 --shell /usr/sbin/nologin app

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt 

COPY --chown=app:app . .

# Runtime configuration read by config/config.py. Override with -e or --env-file.
ENV LLM_BASE_URL="" \
    LLM_API_KEY="" \
    LLM_MODEL_ID="" \
    VOYAGE_API_KEY="" \
    MDB_CONNECTION_STRING="" \
    JWT_SECRET=""

EXPOSE 8080

USER app

# 0.0.0.0 so published ports reach the process; 127.0.0.1 is only reachable inside the container.
ENTRYPOINT ["fastapi", "run", "fastapi_main.py", "--host", "0.0.0.0", "--port", "8080"]
