import h2o
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import shap
from h2o.automl import H2OAutoML
from sklearn.model_selection import train_test_split
from xai_commun import REPORTS

h2o.init(url="http://127.0.0.1:54321")
data = pd.read_csv("data/transactions.csv")
train, test = train_test_split(data, test_size=0.25, random_state=42)
htrain, htest = h2o.H2OFrame(train), h2o.H2OFrame(test)
for frame in (htrain, htest):
    frame["fraude"] = frame["fraude"].asfactor()
automl = H2OAutoML(max_models=10, seed=42, exclude_algos=["DeepLearning"], sort_metric="AUC")
automl.train(y="fraude", training_frame=htrain)
model = automl.get_best_model(algorithm="xgboost")
if model is None:
    # H2O-3 ne fournit pas XGBoost sous Windows : on explique le meilleur GBM (arbres, SHAP en log-cote)
    print("XGBoost indisponible sur ce poste : explication du meilleur GBM")
    model = automl.get_best_model(algorithm="gbm")
print("modele explique :", model.model_id)
print(model.varimp(use_pandas=True)[["variable", "scaled_importance"]].round(3).to_string(index=False))
case = h2o.H2OFrame(pd.DataFrame([{"montant": 1800., "anciennete": 30, "freq_24h": 4, "nuit": 1}]))
contributions = model.predict_contributions(case).as_data_frame().round(3)
print("Mme Benali (log-cote) :", contributions.iloc[0].to_dict())
print("P(fraude) =", round(model.predict(case).as_data_frame()["p1"][0], 3))
raw = model.predict_contributions(htest.drop("fraude")).as_data_frame()
features = test.drop(columns="fraude")
explanation = shap.Explanation(values=raw[features.columns].values, base_values=raw["BiasTerm"].values,
                               data=features.values, feature_names=list(features.columns))
shap.plots.beeswarm(explanation, show=False)
plt.savefig(REPORTS / "h2o_shap.png", dpi=110, bbox_inches="tight")
