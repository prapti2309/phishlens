FROM --platform=linux/amd64 python:3.12-slim

WORKDIR /app
COPY services/inference/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY models/phishlens_pipeline.joblib ./models/phishlens_pipeline.joblib
COPY models/model_metadata.json ./models/model_metadata.json
COPY services/inference/app/ ./services/inference/app/

EXPOSE 8000
CMD ["uvicorn", "services.inference.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
