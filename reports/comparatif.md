# TP 5 — Tableau comparatif des approches (jeu `transactions.csv`, classe 1 = fraude)

| Approche | F1 classe 1 | Temps humain | Temps machine | Coût | Explicabilité | Export |
|---|---|---|---|---|---|---|
| Référence : régression logistique (`src/reference.py`) | 0,7407 | 5 min | < 1 s | 0 MAD | totale (coefficients) | aucun |
| Manuel, TP 3 (forêt 500 arbres, profondeur 16) | **0,8669** | ≈ 2 h (TP 1 à 3) | ≈ 16 s par exécution | 0 MAD | moyenne (500 arbres, importances) | MLflow |
| FLAML, 10 s | 0,8359 (XGBoost) | 5 min | 10 s | 0 MAD | bonne (un seul modèle) | MLflow |
| FLAML, 60 s | 0,8636 (LightGBM) | 5 min | 60 s | 0 MAD | bonne (un seul modèle) | MLflow |
| FLAML, 120 s | 0,8636 (LightGBM) | 5 min | 120 s | 0 MAD | bonne (un seul modèle) | MLflow |
| Orange, Gradient Boosting | 0,837 ¹ | ≈ 45 min (étapes 4 à 6) | quelques secondes | 0 MAD | moyenne (ensemble d'arbres, widgets d'explication du TP 8) | `.pkcls` (≈ 320 Ko) |
| KNIME, régression logistique | 0,773 | ≈ 50 min (étapes 7 à 9, pour les trois modèles) | quelques secondes | 0 MAD | bonne (coefficients) | `.knwf` |
| KNIME, Random Forest (réglages par défaut) | 0,165 ² | inclus ci-dessus | quelques secondes | 0 MAD | moyenne | `.knwf` |
| KNIME, Gradient Boosted Trees (réglages par défaut) | 0,515 ² | inclus ci-dessus | quelques secondes | 0 MAD | moyenne | `.knwf` |
| KNIME, composant AutoML | XGBoost retenu, score non relevé ³ | ≈ 10 min | plusieurs minutes (validation croisée) | 0 MAD | faible à moyenne | workflow de déploiement (`models/knime-automl`) |

Notes :
- F1 de KNIME : recalculés à partir des matrices de confusion enregistrées par les trois nœuds Scorer de `tp5-fraude.knwf`, sur 1 250 lignes de test dont 142 fraudes.
- ¹ Valeur de l'énoncé. Notre propre relevé d'Orange n'a pas été conservé, et Orange n'est plus installé sur le poste.
- ² Rappel très faible : 13 fraudes détectées sur 142 pour la forêt, 53 sur 142 pour le Gradient Boosting. Cause la plus probable : avec les réglages par défaut, chaque arbre ne voit que √4 = 2 variables sur 4, tirées une fois pour tout l'arbre (« Square root », sans tirage à chaque nœud). La moitié des arbres n'ont donc jamais accès à `montant`, la variable la plus discriminante.
- ³ Score à relire dans la vue du composant, dans KNIME.
- Temps humain : ordre de grandeur, d'après le minutage de l'énoncé.
- Comparaison : les protocoles diffèrent (partage non stratifié pour FLAML et le manuel, stratifié pour Orange et KNIME). Un écart de quelques centièmes n'est pas significatif : en validation croisée, le F1 d'un même modèle varie de ±0,025 (TP 2, question 6).

## Dans quel contexte recommander chaque approche ?

1. **Le réglage manuel** quand on doit maîtriser et justifier chaque choix (secteur réglementé, audit), et qu'on a le temps. C'est le meilleur F1 ici, et il est entièrement traçable dans MLflow.
2. **FLAML** pour obtenir vite un modèle solide, dans du code versionné : 60 s de calcul suffisent pour égaler le manuel à moins d'une fraude près. C'est le bon outil pour fixer une référence ou réentraîner automatiquement (TP 7).
3. **Orange** pour explorer et enseigner : on visualise les données, on compare cinq algorithmes et on comprend l'effet d'une normalisation en quelques clics. On l'utilise avant d'écrire du code.
4. **KNIME** pour des analystes qui industrialisent des flux de données sans coder (préparation, jointures, rapports). Ses réglages par défaut doivent être vérifiés : ici, ils dégradent fortement les forêts.
5. **Le composant AutoML de KNIME**, quand l'équipe vit déjà dans KNIME et veut un workflow de déploiement prêt à l'emploi. La mise en service réelle demande KNIME Business Hub, qui est payant.
