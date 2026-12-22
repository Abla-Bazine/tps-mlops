from lime.lime_tabular import LimeTabularExplainer
from xai_commun import CAS, X, Xtr, m

print("regles :", LimeTabularExplainer(Xtr.values, feature_names=list(X.columns), mode="classification",
                                       class_names=["legitime", "fraude"], random_state=0)
      .explain_instance(CAS.values[0], m.predict_proba, num_features=4).as_list())
for size in [500, 2000]:
    print(f"--- {size} voisins ---")
    for seed in range(5):
        explainer = LimeTabularExplainer(Xtr.values, feature_names=list(X.columns), mode="classification",
                                         class_names=["legitime", "fraude"], random_state=seed)
        weights = explainer.explain_instance(CAS.values[0], m.predict_proba,
                                             num_features=4, num_samples=size).as_list()
        print(f"graine {seed}: {weights}")
