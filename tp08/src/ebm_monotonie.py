import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from interpret.glassbox import ExplainableBoostingClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import partial_dependence
from sklearn.metrics import f1_score
from sklearn.tree import DecisionTreeClassifier
from xai_commun import CAS, REPORTS, Xte, Xtr, m, yte, ytr

ebm = ExplainableBoostingClassifier(interactions=0, random_state=42).fit(Xtr, ytr)
print("EBM F1 =", round(f1_score(yte, ebm.predict(Xte)), 4))
print("Mme Benali :", ebm.explain_local(CAS).data(0))
fig, ax = plt.subplots(figsize=(7, 4))
for constraints, label in [(None, "sans contrainte"), ([1, -1, 1, 1], "avec contrainte")]:
    model = HistGradientBoostingClassifier(random_state=0, monotonic_cst=constraints).fit(Xtr, ytr)
    print(f"boosting {label}: F1 = {f1_score(yte, model.predict(Xte)):.4f}")
    pd = partial_dependence(model, Xte.astype(float), ["anciennete"], method="brute", response_method="predict_proba", grid_resolution=60)
    ax.plot(pd["grid_values"][0], pd["average"][0], label=label)
ax.set_xlabel("anciennete (mois)"); ax.set_ylabel("P(fraude) moyenne"); ax.legend()
plt.tight_layout(); plt.savefig(REPORTS / "monotonie.png", dpi=120)
forest_train, forest_test = m.predict(Xtr), m.predict(Xte)
for depth in [3, 5]:
    surrogate = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(Xtr, forest_train)
    agreement = surrogate.predict(Xte) == forest_test
    print(f"substitut prof. {depth} : accord {agreement.mean():.1%}, accord sur les fraudes {agreement[forest_test == 1].mean():.1%}")
