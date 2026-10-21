import os
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Prometheus metrics
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(
    title="Customer Churn Prediction API",
    version="1.0"
)

# App creation
app = FastAPI(
    title="Customer Churn Prediction API",
    version="1.0"
)

# Load train model
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "model_pipeline", "model.joblib")

try:
    model = joblib.load(MODEL_PATH)
    print("Model loaded successfully!")
except Exception as e:
    model = None
    print(f"Error loading model: {e}")

# Expected input
class CustomerData(BaseModel):
    tenure: int
    MonthlyCharges: float
    TotalCharges: float
    Contract: str
    InternetService: str
    PaymentMethod: str

    # Test for Swagger
    class Config:
        json_schema_extra = {
            "example": {
                "tenure": 12,
                "MonthlyCharges": 70.35,
                "TotalCharges": 844.20,
                "Contract": "Month-to-month",
                "InternetService": "Fiber optic",
                "PaymentMethod": "Electronic check"
            }
        }

# Endpoint for Azure
@app.get("/healthz")
def health():
    if model is not None:
        return {"status": "healthy"}
    raise HTTPException(status_code=503, detail="Model not loaded")

# Main interface endpoint
@app.post("/predict")
def predict(customer: CustomerData):
    if model is None:
        raise HTTPException(status_code=503, detail="Model is not available")
    
    # Convert client data to DataFrame
    data = pd.DataFrame([customer.model_dump()])
    
    # Prediction
    prediction = int(model.predict(data)[0])
    probability = float(model.predict_proba(data)[0][1])
    
    return {
        "churn_prediction": prediction,
        "churn_probability": round(probability, 4)
    }

# endpoint /metrics
Instrumentator().instrument(app).expose(app)