import os
import uuid
import logging
from datetime import datetime
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
import pickle
import numpy as np

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)

MODEL_PATH = os.getenv("MODEL_PATH", "model.pkl")
SCALER_PATH = os.getenv("SCALER_PATH", "scaler.pkl")
MODEL_VERSION = os.getenv("MODEL_VERSION", "1.0.0")

try:
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    with open(SCALER_PATH, "rb") as f:
        scaler = pickle.load(f)
    logger.info(f"Модель загружена: {MODEL_PATH}, версия {MODEL_VERSION}")
except Exception as e:
    logger.error(f"Ошибка загрузки модели: {e}")
    raise

app = FastAPI(
    title="Кредитный классификатор",
    description="API для предсказания одобрения кредита (kNN)",
    version=MODEL_VERSION
)

class LoanApplication(BaseModel):
    Age: int = Field(..., ge=18, le=100, description="Возраст (18-100)")
    Income: float = Field(..., ge=0, description="Доход в год ($)")
    LoanAmount: float = Field(..., ge=0, description="Сумма кредита ($)")
    CreditScore: int = Field(..., ge=300, le=850, description="Кредитный рейтинг (300-850)")
    YearsExperience: int = Field(..., ge=0, le=50, description="Опыт работы (лет)")
    Gender: int = Field(..., ge=0, le=1, description="Пол: 1=мужчина, 0=женщина")
    Education: int = Field(..., ge=0, le=3, description="Образование: 0-3")
    EmploymentType: int = Field(..., ge=0, le=2, description="Занятость: 0=безработный, 1=самозанятый, 2=наёмный")

    model_config = {
        "json_schema_extra": {
            "example": {
                "Age": 30,
                "Income": 50000.0,
                "LoanAmount": 20000.0,
                "CreditScore": 650,
                "YearsExperience": 5,
                "Gender": 1,
                "Education": 1,
                "EmploymentType": 2
            }
        }
    }

class PredictionResponse(BaseModel):
    request_id: str
    prediction: int
    message: str
    probability: float
    model_version: str
    timestamp: str

@app.get("/")
def root():
    return {"message": "Кредитный классификатор API", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok", "model_version": MODEL_VERSION}

@app.get("/version")
def version():
    return {"model_version": MODEL_VERSION, "model_path": MODEL_PATH}

@app.post("/predict", response_model=PredictionResponse)
def predict(application: LoanApplication, request: Request):
    request_id = str(uuid.uuid4())
    timestamp = datetime.utcnow().isoformat()

    if not application:
        logger.warning(f"[{request_id}] Пустой запрос")
        raise HTTPException(status_code=400, detail="Пустой запрос")

    data = [
        application.Age,
        application.Income,
        application.LoanAmount,
        application.CreditScore,
        application.YearsExperience,
        application.Gender,
        application.Education,
        application.EmploymentType
    ]

    try:
        input_array = np.array(data).reshape(1, -1)
        input_scaled = scaler.transform(input_array)
        prediction = int(model.predict(input_scaled)[0])
        proba = model.predict_proba(input_scaled)[0]
        probability = float(proba[1])

        if prediction == 1:
            message = "Кредит одобрен"
        else:
            message = "В кредите отказано"

        logger.info(f"[{request_id}] prediction={prediction}, probability={probability:.3f}")

        return PredictionResponse(
            request_id=request_id,
            prediction=prediction,
            message=message,
            probability=round(probability, 4),
            model_version=MODEL_VERSION,
            timestamp=timestamp
        )

    except Exception as e:
        logger.error(f"[{request_id}] Ошибка предсказания: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка предсказания: {str(e)}")
