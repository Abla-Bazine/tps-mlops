# TP 8 — Résultats réellement obtenus sur ce poste

Scripts lancés avec `.venv\Scripts\python.exe`, depuis la racine du dépôt. Les fichiers produits sont dans `artifacts/`.

| Étape | Résultat observé |
|---|---|
| Importance | P(fraude) Mme Benali = 0,6738. Importances par permutation : montant 0,591 ; fréquence 0,265 ; ancienneté 0,263 ; nuit 0,193. |
| PDP/ICE | Montant : 0,004–0,447 ; ancienneté : 0,033–0,239. |
| SHAP local | Base 0,1153 ; nuit +0,2977 ; montant +0,1666 ; ancienneté +0,0863 ; fréquence +0,0078. Somme = prédiction 0,6738. |
| Contrefactuels | Paiement de jour : 0,035 ; montant ≤ 690 MAD : 0,433 ; ancienneté ≥ 64 mois : 0,225. |
| Fuite | F1 0,9323 ; `statut_enquete` a une importance par permutation de 0,754. Le modèle et les données de cet exercice sont enregistrés sous `artifacts/models/` et `artifacts/data/`. |
| Modèles lisibles | Logistique brute F1 0,7407 ; log(montant) F1 0,8593 ; arbre profondeur 3 F1 0,5737 ; forêt F1 0,8636. |
| SHAP global | Montant 0,1155 ; ancienneté 0,0578 ; nuit 0,0572 ; fréquence 0,0555. |
| LIME | Montant et nuit restent positifs sur les répétitions ; les poids faibles d'ancienneté et de fréquence changent de signe selon graine et voisinage. Seuil de règle local affiché : montant > 1309,56. |
| EBM / monotonie | EBM F1 0,8538 ; P locale 0,9276. Boosting F1 0,8390 sans contrainte et 0,8527 avec contraintes. Substitut profondeur 3 : 92,1 % d'accord global, 56,9 % sur les fraudes prédites par la forêt. |
| Équité fictive | A : taux d'alerte 0,0783, fausses alertes 0,0108, rappel 0,8462 ; B : 0,1506, 0,0213, 0,8551. |
| Journalisation MLflow | Réussie dans `artifacts/mlflow.db` et les artefacts de cette expérience dans `artifacts/`. |

La fiche de TP annonce P=0,8899 pour Mme Benali (et 0,984 pour l'EBM), alors que le modèle présent dans `models/model.pkl` donne respectivement 0,6738 et 0,9276 dans cet environnement. Le F1 global de la forêt reste 0,8636 et les importances globales concordent largement avec le support. L'écart local indique que le fichier modèle fourni n'est pas la même instance que celle utilisée pour préparer ces points de contrôle ; aucun modèle racine n'a été remplacé.

## Partie B (exécutée le 25/11/2026)

| Étape | Résultat observé |
|---|---|
| Prefect, modèle du TP 3 (`rustling-tench`) | `importances : montant 0.586, freq_24h 0.283, anciennete 0.264, nuit 0.194` → `explications plausibles : montant en tete (44%)` → **Completed** |
| Prefect, modèle avec fuite (`finicky-raccoon`) | `ValueError: variables non autorisees : ['statut_enquete']` → **Failed** |
| H2O AutoML | XGBoost n'est pas disponible dans H2O-3 sous Windows (`AutoML: XGBoost is not available; skipping it`). Le script explique donc le meilleur modèle d'arbres disponible de la même recherche : `GBM_1_AutoML_2_20261125_140914`. |
| H2O, importances | montant 1,000 ; freq_24h 0,399 ; anciennete 0,340 ; nuit 0,279 |
| H2O, Mme Benali (log-cote) | montant +2,683 ; anciennete +1,226 ; freq_24h −0,302 ; nuit +3,699 ; BiasTerm −5,846 → somme 1,46 → P(fraude) = 1/(1+e^−1,46) = **0,811** |
| Graphique | `artifacts/reports/h2o_shap.png` |

Comme dans le support, nuit et montant restent les deux causes principales, ici dans l'ordre nuit puis montant. Les contributions sont en log-cote : elles ne se comparent pas directement aux probabilités de la forêt.

Les deux exécutions Prefect sont visibles dans l'interface (Runs), l'une verte, l'autre rouge. La tâche de contrôle est aussi intégrée au flux `reentrainement` du TP 7 (`tp7/flow_mlops.py`).

## Étape 12 — Orange Explain (26/11/2026)

Orange 3.40 (installation du TP 5, `%LOCALAPPDATA%\Programs\Orange`) ; add-on installé avec `pip install orange3-explain` (Orange3-Explain 0.6.11, shap 0.54.1). L'installation a fait passer scikit-learn de 1.5.2 à 1.9.1 dans l'environnement Orange ; Orange fonctionne toujours (`pip check` sans conflit).

Le workflow `workflows/explication-tp8.ows` reprend le File (`fraude` en cible catégorielle) et le Data Sampler (75 %, stratifié, reproductible) du workflow du TP 5, puis Random Forest (100 arbres, reproductible), Feature Importance, Explain Model, ICE et Explain Prediction, reliés comme dans la fiche ; second File sur `workflows/benali.csv`. Les widgets ont été exécutés hors écran (sans fenêtre) par script et le fichier `.ows` a été écrit avec leurs réglages ; il s'ouvre dans Orange par File > Open.

| Widget | Résultat sur ce poste | Support |
|---|---|---|
| Data Sampler | 3 750 / 1 250 lignes | — |
| Feature Importance (baisse d'AUC, 5 permutations) | montant 0,275 > nuit 0,094 > freq_24h 0,083 > anciennete 0,058 | identique |
| Explain Model (classe 1), moyenne des \|SHAP\| | montant 0,116 > anciennete 0,065 > freq_24h 0,060 > nuit=1 0,034 ≈ nuit=0 0,032 | même lecture que le beeswarm |
| ICE montant (classe 1, centré) | courbe moyenne croissante : +0,04 à 500, +0,07 à 950, +0,19 à 1 960, plateau vers +0,8 au-delà de 10 000 | — |
| Explain Prediction, Mme Benali (classe 1) | prédiction **0,78** ; valeur de base **0,11** ; montant +0,25 ; nuit=1 +0,16 et nuit=0 +0,13 (total nuit +0,29) ; anciennete +0,11 ; freq_24h +0,02 | 0,91 ; 0,11 ; montant +0,38 ; nuit +0,36 ; anciennete +0,09 ; freq_24h −0,03 |

Captures : `artifacts/reports/orange_feature_importance.png`, `orange_explain_model.png`, `orange_ice_montant.png`, `orange_explain_prediction.png`. Valeurs brutes : `workflows/resultats_orange.json`.

Lecture : Feature Importance et la valeur de base sont identiques au support, mais Explain Prediction donne 0,78 au lieu de 0,91 pour Mme Benali. La cause n'a pas été établie ; une piste est la version de scikit-learn de l'environnement Orange (1.9.1 ici). Le diagnostic reste le même : montant et nuit sont les deux principales causes de l'alerte, et la contribution de nuit est partagée entre les colonnes nuit=0 et nuit=1.
