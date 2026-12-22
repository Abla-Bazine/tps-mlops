"""Orchestre le pipeline DVC et contrôle la qualité avant notification."""
import json
import subprocess

import joblib
import pandas as pd
import yaml
from prefect import flow, get_run_logger, task
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split

FEATURES_AUTORISEES = {"montant", "anciennete", "freq_24h", "nuit"}


@task(retries=2, retry_delay_seconds=10)
def rejouer_pipeline():
    result = subprocess.run(["dvc", "repro"], capture_output=True, text=True)
    logger = get_run_logger()
    logger.info(result.stdout[-800:])
    if result.returncode:
        raise RuntimeError(result.stderr[-500:])
    return "pipeline rejoue"


@task
def lire_metriques():
    with open("reports/metrics.json", encoding="utf-8") as f:
        return json.load(f)


@task
def valider(metrics):
    with open("params.yaml", encoding="utf-8") as f:
        threshold = yaml.safe_load(f)["validation"]["seuil_f1"]
    if metrics["f1"] < threshold:
        raise ValueError(f"F1 {metrics['f1']} < seuil {threshold} : modele refuse")
    get_run_logger().info(f"F1 {metrics['f1']} >= {threshold} : modele accepte")
    return True


@task
def controler_explicabilite():
    """Refuse les variables inconnues ou une importance excessivement concentrée."""
    model = joblib.load("models/model.pkl")
    data = pd.read_csv("data/transactions.csv")
    X, y = data.drop(columns="fraude"), data["fraude"]
    _, Xte, _, yte = train_test_split(X, y, test_size=0.25, random_state=42)
    result = permutation_importance(model, Xte, yte, scoring="f1", n_repeats=5, random_state=0)
    importance = pd.Series(result.importances_mean, index=X.columns).sort_values(ascending=False)
    logger = get_run_logger()
    logger.info("importances : " + ", ".join(f"{name} {value:.3f}" for name, value in importance.items()))
    forbidden = set(importance.index) - FEATURES_AUTORISEES
    if forbidden:
        raise ValueError(f"variables non autorisees : {sorted(forbidden)}")
    share = importance.iloc[0] / importance.clip(lower=0).sum()
    if share > 0.6:
        raise ValueError(f"{importance.index[0]} represente {share:.0%} de l importance")
    logger.info(f"explications plausibles : {importance.index[0]} en tete ({share:.0%})")


@task
def notifier(metrics):
    get_run_logger().info(f"NOTIFICATION equipe : nouveau modele F1={metrics['f1']}")


@flow(name="reentrainement-fraude", log_prints=True)
def reentrainement():
    rejouer_pipeline()
    metrics = lire_metriques()
    valider(metrics)
    controler_explicabilite()
    notifier(metrics)


if __name__ == "__main__":
    reentrainement()
