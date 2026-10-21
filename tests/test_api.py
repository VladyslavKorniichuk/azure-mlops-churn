from fastapi.testclient import TestClient
from app.main import app

# Virtual client fot testing
client = TestClient(app)

def test_healthz():
    # Stability test (should return 200)
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_predict_success():
    # Prediction test with valid data (200 OK)
    payload = {
        "tenure": 24,
        "MonthlyCharges": 55.50,
        "TotalCharges": 1332.00,
        "Contract": "One year",
        "InternetService": "DSL",
        "PaymentMethod": "Credit card (automatic)"
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert "churn_prediction" in data
    assert "churn_probability" in data
    assert data["churn_prediction"] in [0, 1]
    assert 0.0 <= data["churn_probability"] <= 1.0

def test_predict_invalid_data():
    # Validation test (if input isn't a number) 422 Unprocessable Content
    invalid_payload = {
        "tenure": "not-an-integer",  # Error
        "MonthlyCharges": 55.50,
        "TotalCharges": 1332.00,
        "Contract": "One year",
        "InternetService": "DSL",
        "PaymentMethod": "Credit card (automatic)"
    }
    response = client.post("/predict", json=invalid_payload)
    assert response.status_code == 422