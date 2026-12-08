from fastapi import FastAPI
from pydantic import BaseModel
import pickle
import numpy as np

app = FastAPI()

with open('model.pkl', 'rb') as f:
    model = pickle.load(f)

with open('scaler.pkl', 'rb') as f:
    scaler = pickle.load(f)

class LoanApplication(BaseModel):
    Age: int
    Income: float
    LoanAmount: float
    CreditScore: int
    YearsExperience: int
    Gender: int
    Education: int
    EmploymentType: int

@app.get("/")
def root():
    return "Руслан, надеюсь проект вам понравится)"

@app.post("/predict")
def predict(application: LoanApplication):
    
    data = [application.Age,
            application.Income,
            application.LoanAmount,
            application.CreditScore,
            application.YearsExperience,
            application.Gender,
            application.Education,
            application.EmploymentType]
    
    input_array = np.array(data).reshape(1, -1)
    
    input_scaled = scaler.transform(input_array)
    
    prediction = model.predict(input_scaled)[0]
    
    if prediction == 1:
        message = "Кредит одобрен"
        
    else:
        message = "В кредите отказано"
    
    return {"message": message}