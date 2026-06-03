"""FastAPI service for the CAD risk model. Run on Azure App Service with startup command:
   gunicorn -w 2 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000 app:app
"""
import json, joblib, pandas as pd
import model_utils  # noqa: F401  <- REQUIRED so joblib can reload the custom pipeline
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="CAD Risk API", version="1.0.0")
model = joblib.load("model.pkl")
try:
    THRESHOLD = json.load(open("metadata.json"))["chosen_threshold"]
except Exception:
    THRESHOLD = 0.12

class Patient(BaseModel):
    age: int = Field(ge=18, le=120); sex: int = Field(ge=0, le=1)
    cp: int = Field(ge=0, le=3); trestbps: float = Field(ge=60, le=260)
    chol: float = Field(ge=80, le=700); fbs: int = Field(ge=0, le=1)
    restecg: int = Field(ge=0, le=2); thalach: float = Field(ge=50, le=230)
    exang: int = Field(ge=0, le=1); oldpeak: float = Field(ge=0, le=10)
    slope: int = Field(ge=0, le=2); ca: float = Field(ge=0, le=3)
    thal: int = Field(ge=1, le=3)

@app.get("/")
def home():
    return {"status": "ok", "message": "CAD Risk API. POST patient data to /predict.",
            "threshold": THRESHOLD}

@app.post("/predict")
def predict(p: Patient):
    X = pd.DataFrame([p.model_dump()])
    prob = float(model.predict_proba(X)[:, 1][0])
    return {"cad_probability": round(prob, 4), "high_risk": bool(prob >= THRESHOLD)}
