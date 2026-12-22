import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text
from xai_commun import CAS, X, Xte, Xtr, m, yte, ytr

def log_amount(data):
    data = data.copy()
    data["log_montant"] = np.log10(data.pop("montant"))
    return data

for label, transform in [("montant brut", lambda data: data), ("log(montant)", log_amount)]:
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(transform(Xtr), ytr)
    print(f"logistique, {label:12s} F1 = {f1_score(yte, model.predict(transform(Xte))):.4f}")
coef = pd.Series(model[-1].coef_[0], index=log_amount(Xtr).columns)
print("coefficients standardises :", coef.round(2).to_dict())
for depth in [2, 3, 4, 6, None]:
    tree = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(Xtr, ytr)
    print(f"arbre profondeur {str(depth):4s}: {tree.get_n_leaves():3d} feuilles, F1 = {f1_score(yte, tree.predict(Xte)):.4f}")
tree = DecisionTreeClassifier(max_depth=3, random_state=0).fit(Xtr, ytr)
print(export_text(tree, feature_names=list(X.columns), decimals=1))
print("Mme Benali : feuille", tree.apply(CAS)[0], "| P =", round(tree.predict_proba(CAS)[0, 1], 3))
print("foret     : F1 =", round(f1_score(yte, m.predict(Xte)), 4))
