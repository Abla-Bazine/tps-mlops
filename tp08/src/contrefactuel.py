import numpy as np
from xai_commun import CAS, m

probability = lambda row: m.predict_proba(row)[0, 1]
print("situation reelle       : P =", round(probability(CAS), 3))
case = CAS.copy(); case["nuit"] = 0
print("meme paiement de jour  : P =", round(probability(case), 3))
case = CAS.copy()
for amount in np.arange(1800, 0, -10):
    case["montant"] = amount
    if probability(case) < 0.5:
        print(f"montant <= {amount} MAD     : P =", round(probability(case), 3)); break
case = CAS.copy()
for months in range(30, 121):
    case["anciennete"] = months
    if probability(case) < 0.5:
        print(f"anciennete >= {months} mois  : P =", round(probability(case), 3)); break
