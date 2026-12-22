import pandas as pd
import shap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from xai_commun import REPORTS, Xte, m

sample = Xte.sample(min(400, len(Xte)), random_state=0)
values = shap.TreeExplainer(m)(sample)[:, :, 1]
importance = pd.Series(abs(values.values).mean(0), index=sample.columns)
print(importance.sort_values(ascending=False).round(4).to_string())
shap.plots.beeswarm(values, show=False)
plt.tight_layout()
plt.savefig(REPORTS / "shap_global.png", dpi=120)
plt.close("all")
plt.scatter(sample["montant"], values[:, "montant"].values, c=sample["nuit"], cmap="coolwarm", s=12)
plt.xscale("log")
plt.xlabel("montant (MAD)")
plt.ylabel("contribution SHAP du montant")
plt.colorbar(label="nuit")
plt.tight_layout()
plt.savefig(REPORTS / "shap_montant.png", dpi=120)
