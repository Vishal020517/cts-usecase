from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import pandas as pd

# -----------------------------
# LOAD MODEL & SCALER
# -----------------------------
model = joblib.load("best_risk_model.pkl")
scaler = joblib.load("scaler.pkl")

# -----------------------------
# FASTAPI APP
# -----------------------------
app = FastAPI(
    title="Home Care Risk Monitoring ML API",
    description="Predicts patient risk level for home care monitoring",
    version="1.0"
)

# -----------------------------
# INPUT SCHEMA
# -----------------------------
class PatientData(BaseModel):
    age: int
    gender: int
    chronic_conditions: int
    living_alone: int

    heart_rate: float
    oxygen_saturation: float
    systolic_bp: float
    diastolic_bp: float
    body_temperature: float

    steps_today: float
    sleep_hours: float
    no_activity_hours: float
    medication_adherence: int
    hydration_level: float

    avg_heart_rate_7d: float
    avg_steps_7d: float
    alerts_last_7d: int

# -----------------------------
# RISK PREDICTION ENDPOINT
# -----------------------------
@app.post("/predict-risk")
def predict_risk(data: PatientData):
    df = pd.DataFrame([data.dict()])
    df_scaled = scaler.transform(df)

    probs = model.predict_proba(df_scaled)[0]
    prediction = model.predict(df_scaled)[0]

    risk_map = {0: "LOW", 1: "MEDIUM", 2: "HIGH"}

    return {
        "low_risk": round(float(probs[0]), 3),
        "medium_risk": round(float(probs[1]), 3),
        "high_risk": round(float(probs[2]), 3),
        "predicted_class": risk_map[prediction]
    }

# -----------------------------
# HEALTH CHECK
# -----------------------------
@app.get("/")
def health_check():
    return {"status": "ML API is running"}
