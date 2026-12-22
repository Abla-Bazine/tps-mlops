import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.inspection import PartialDependenceDisplay, partial_dependence
from xai_commun import REPORTS, Xte, m

Xf = Xte.astype(float)
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
PartialDependenceDisplay.from_estimator(m, Xf, ["montant", "anciennete"], kind="both",
                                       subsample=60, random_state=0, ax=ax)
plt.tight_layout()
plt.savefig(REPORTS / "pdp_ice.png", dpi=120)
for feature in ["montant", "anciennete"]:
    average = partial_dependence(m, Xf, [feature], kind="average")["average"][0]
    print(f"{feature:11s} PDP de {average.min():.3f} a {average.max():.3f}")
