import numpy as np
import pandas as pd
from fairlearn.metrics import MetricFrame, false_positive_rate, selection_rate
from sklearn.metrics import recall_score
from xai_commun import Xte, m, yte

rng = np.random.default_rng(7)
p_b = np.where(Xte["anciennete"] < 24, 0.75, 0.25)
group = pd.Series(np.where(rng.random(len(Xte)) < p_b, "B", "A"), index=Xte.index, name="groupe")
prediction = m.predict(Xte)
frame = MetricFrame(metrics={"taux_alerte": selection_rate, "fausses_alertes": false_positive_rate,
                             "rappel": recall_score}, y_true=yte, y_pred=prediction, sensitive_features=group)
print(frame.by_group.round(4).to_string())
print("taux reel de fraude :", yte.groupby(group).mean().round(4).to_dict())
print("ecart entre groupes :", frame.difference().round(4).to_dict())
