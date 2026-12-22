import sys
import joblib
import pandas as pd
from prefect import flow, get_run_logger, task
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split

AUTORISEES = {"montant", "anciennete", "freq_24h", "nuit"}


@task
def expliquer(model_path, data_path):
    model, df = joblib.load(model_path), pd.read_csv(data_path)
    X, y = df.drop(columns="fraude"), df["fraude"]
    _, Xte, _, yte = train_test_split(X, y, test_size=0.25, random_state=42)
    result = permutation_importance(model, Xte, yte, scoring="f1", n_repeats=5, random_state=0)
    return pd.Series(result.importances_mean, index=X.columns).sort_values(ascending=False)


@task
def controler(importance):
    logger = get_run_logger()
    logger.info("importances : " + ", ".join(f"{key} {value:.3f}" for key, value in importance.items()))
    forbidden = set(importance.index) - AUTORISEES
    if forbidden:
        raise ValueError(f"variables non autorisees : {sorted(forbidden)}")
    share = importance.iloc[0] / importance.clip(lower=0).sum()
    if share > 0.6:
        raise ValueError(f"{importance.index[0]} represente {share:.0%} de l importance")
    logger.info(f"explications plausibles : {importance.index[0]} en tete ({share:.0%})")


@flow(name="controle-explicabilite")
def controle(model_path="models/model.pkl", data_path="data/transactions.csv"):
    controler(expliquer(model_path, data_path))


if __name__ == "__main__":
    controle(*sys.argv[1:])
