FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY model.pkl .
COPY scaler.pkl .

ENV MODEL_PATH=model.pkl
ENV SCALER_PATH=scaler.pkl
ENV MODEL_VERSION=1.0.0
ENV LOG_LEVEL=INFO

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
