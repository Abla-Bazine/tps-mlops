import socket
import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

VERSION = "1.0"
HOTE = socket.gethostname()
modele = joblib.load("models/model.pkl")
app = FastAPI(title="API de detection de fraude")

class Transaction(BaseModel):
    montant: float
    anciennete: int
    freq_24h: int
    nuit: int

@app.get("/health")
def health():
    return {"statut": "ok", "version": VERSION, "hote": HOTE}

@app.post("/predict")
def predict(transaction: Transaction):
    features = pd.DataFrame([transaction.model_dump()])
    probability = float(modele.predict_proba(features)[0, 1])
    return {"fraude": probability > 0.5, "probabilite": round(probability, 4),
            "version": VERSION, "hote": HOTE}
