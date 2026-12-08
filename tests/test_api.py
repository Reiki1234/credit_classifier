import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_version():
    response = client.get("/version")
    assert response.status_code == 200
    assert "model_version" in response.json()

def test_predict_valid():
    payload = {
        "Age": 30, "Income": 50000.0, "LoanAmount": 20000.0,
        "CreditScore": 650, "YearsExperience": 5,
        "Gender": 1, "Education": 1, "EmploymentType": 2
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "prediction" in data
    assert "probability" in data
    assert "request_id" in data

def test_predict_invalid_age():
    payload = {
        "Age": 10, "Income": 50000.0, "LoanAmount": 20000.0,
        "CreditScore": 650, "YearsExperience": 5,
        "Gender": 1, "Education": 1, "EmploymentType": 2
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422

def test_predict_empty():
    response = client.post("/predict", json={})
    assert response.status_code == 422