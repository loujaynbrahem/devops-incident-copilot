FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    for i in 1 2 3 4 5 6 7 8; do \
      pip install --retries 10 --timeout 60 -r requirements.txt && exit 0; \
      echo "pip failed, retry $i"; sleep 5; \
    done; exit 1
COPY src ./src
COPY data ./data
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]