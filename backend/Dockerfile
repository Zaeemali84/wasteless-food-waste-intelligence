FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install lightweight backend dependencies (no PyTorch / Render 512 MB safe)
COPY backend/requirements.txt ./requirements.txt
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy backend code, pre-trained ML pipeline, and prebuilt FAISS index
COPY backend/app ./app
COPY backend/artifacts ./artifacts

# Copy cleaned processed dataset (raw competition files are never shipped)
COPY data/processed/cleaned_food_waste.csv ./data/processed/cleaned_food_waste.csv

ENV CLEAN_DATA_PATH=/app/data/processed/cleaned_food_waste.csv \
    MODEL_PATH=/app/artifacts/linear_regression_pipeline.joblib \
    FAISS_INDEX_DIR=/app/artifacts/faiss_index

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
