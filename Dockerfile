FROM python:3.12-slim
WORKDIR /service
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY engine.py dashboard.py api.py ./
COPY data ./data
USER 10001
CMD ["sh","-c","exec python -m uvicorn api:app --host 0.0.0.0 --port ${PORT:-8080}"]
