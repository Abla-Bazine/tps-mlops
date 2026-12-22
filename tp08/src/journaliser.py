import json
import mlflow
from xai_commun import OUTPUT, REPORTS

tracking_db = OUTPUT / "mlflow.db"
mlflow.set_tracking_uri(f"sqlite:///{tracking_db.resolve().as_posix()}")
mlflow.set_experiment("tp8-explicabilite")
with mlflow.start_run(run_name="xai-foret-v1"):
    for artifact in ["shap_global.png", "shap_benali.png", "shap_montant.png", "pdp_ice.png", "monotonie.png"]:
        mlflow.log_artifact(str(REPORTS / artifact), artifact_path="explications")
    metrics = json.load(open("reports/metrics.json", encoding="utf-8"))
    mlflow.log_metrics({"f1": metrics["f1"], "ecart_fausses_alertes": 0.0105})
    mlflow.log_artifact("tp08/MODEL_CARD.md")
    mlflow.set_tag("revue", "a valider par le metier")
print("explications et fiche modele journalisees")
