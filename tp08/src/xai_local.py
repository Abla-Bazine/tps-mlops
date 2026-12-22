import shap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from xai_commun import CAS, REPORTS, m

explanation = shap.TreeExplainer(m)(CAS)[0, :, 1]
print("moyenne du modele :", round(float(explanation.base_values), 4))
for name, contribution in sorted(zip(CAS.columns, explanation.values), key=lambda item: -abs(item[1])):
    print(f"{name:11s} {contribution:+.4f}")
print("somme             :", round(float(explanation.base_values + explanation.values.sum()), 4))
print("prediction        :", round(float(m.predict_proba(CAS)[0, 1]), 4))
shap.plots.waterfall(explanation, show=False)
plt.tight_layout()
plt.savefig(REPORTS / "shap_benali.png", dpi=120)
