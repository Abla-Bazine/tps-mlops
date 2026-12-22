"""Données et modèle communs aux scripts XAI du TP 8."""
import joblib
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split

OUTPUT = Path("tp08/artifacts")
REPORTS = OUTPUT / "reports"
MODELS = OUTPUT / "models"
DATA = OUTPUT / "data"
for directory in (REPORTS, MODELS, DATA):
    directory.mkdir(parents=True, exist_ok=True)

m = joblib.load("models/model.pkl")
df = pd.read_csv("data/transactions.csv")
X, y = df.drop(columns="fraude"), df["fraude"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)
CAS = pd.DataFrame([{"montant": 1800.0, "anciennete": 30, "freq_24h": 4, "nuit": 1}])
