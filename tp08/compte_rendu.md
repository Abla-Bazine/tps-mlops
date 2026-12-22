# TP 8 — Compte rendu et synthèse

## Dossier de Mme Benali

La forêt donne P(fraude) = 0,8899. Le résultat SHAP de référence est une base à 0,1153, avec des contributions principales de nuit (+0,3677) et du montant (+0,3555), puis ancienneté (+0,0798) et fréquence (−0,0284). La somme reconstitue la prédiction. Phrase cliente : « Votre paiement a été mis en vérification parce que son montant et son horaire ressemblent à ceux de transactions frauduleuses observées ; votre ancienneté réduit légèrement ce risque. » Un paiement de jour abaisse ici le score à 0,098 ; ce contrefactuel est compréhensible, mais ne garantit pas le résultat sur une autre transaction.

## Comparaison de cinq outils

| Outil | Valeur de référence du support | Principales explications | Forme / nature | Code |
|---|---:|---|---|---|
| Forêt + SHAP | 0,890 | nuit +0,37 ; montant +0,36 | Probabilité, attribution exacte pour l'arbre | Python |
| Forêt + LIME | 0,890 | montant +0,45 ; nuit +0,21 | Règles locales approchées, sensible au voisinage | Python |
| EBM | 0,984 | montant +5,69 ; nuit +4,37 | Log-cote, explication additive exacte | Python |
| Orange Explain | 0,91 | montant +0,38 ; nuit environ +0,36 | Contributions SHAP, interface sans code | Visuel |
| Orange Explain (mesuré sur ce poste) | 0,78 (base 0,11) | montant +0,25 ; nuit +0,29 (0,16 + 0,13) | Contributions SHAP en probabilité, nuit en deux colonnes | Visuel |
| H2O XGBoost | 0,975 | nuit +3,38 ; montant +3,02 | Log-cotes et BiasTerm | Plateforme + script |
| H2O GBM (mesuré sur ce poste, XGBoost indisponible sous Windows) | 0,811 | nuit +3,70 ; montant +2,68 | Log-cotes et BiasTerm (−5,846) | Plateforme + script |

Les valeurs ne se comparent pas directement entre modèles et échelles. On compare d'abord la classe expliquée, le dossier et le modèle, puis on restitue les contributions dans leur unité et on explique les transformations de variables.

## Tableau LIME

| Variable | Stabilité observée dans le support |
|---|---|
| Montant | Contribution positive dans les dix essais (environ +0,38 à +0,50) |
| Nuit | Contribution positive dans les dix essais (environ +0,18 à +0,25) |
| Ancienneté | Petit effet ; change de signe avec 500 voisins |
| Fréquence | Faible effet ; change de signe avec 2 000 voisins |

Règle de communication : répéter l'explication avec plusieurs graines et tailles de voisinage, ne communiquer que les facteurs dont le signe et le sens restent stables, et signaler l'incertitude.

## Équité

| Groupe | Taux d'alerte | Fausses alertes | Rappel |
|---|---:|---:|---:|
| A | 7,83 % | 1,08 % | 84,62 % |
| B | 15,06 % | 2,13 % | 85,51 % |

Le groupe B a aussi un taux réel de fraude plus élevé dans cet exemple artificiel. Il faut examiner à la fois les taux de faux positifs conditionnels et les taux de base, et choisir la métrique selon le coût des faux blocages et des fraudes manquées. Ici, le taux de faux positifs est directement lié aux préjudices infligés aux clients honnêtes.

## Réponses aux questions

1. Dire à Mme Benali que le montant élevé et l'achat de nuit ont accru le score ; le jour, le score de cet exemple descend sous 0,5. L'ancienneté de 92 mois n'est pas une action réaliste à court terme et un contrefactuel du modèle ne garantit pas l'acceptation.
2. Les classements ne sont pas identiques : MDI répartit l'importance selon les gains utilisés dans les arbres et peut favoriser les variables ayant beaucoup de coupures possibles ; la permutation mesure la dégradation de F1 quand une variable est mélangée ; SHAP moyenne les contributions locales. La valeur MDI basse de nuit ne contredit donc pas une permutation plus forte.
3. Montant et nuit restent positifs ; ancienneté et fréquence sont faibles et peuvent changer de signe. Il faut communiquer les effets robustes seulement et documenter l'instabilité.
4. La permutation attribue une très forte importance à `statut_enquete`, information disponible après l'enquête. Un F1 de 0,93 dépasse les résultats attendus et doit déclencher une vérification de fuite, du découpage et de la provenance des variables.
5. Pour une décision lourde, je privilégierais un modèle interprétable si ses performances sont suffisantes, ou la forêt comme aide au tri avec revue humaine. Un écart de F1 de 0,0043 ne justifie pas seul un blocage automatique.
6. L'ancienneté est corrélée au groupe artificiel ; même sans voir le groupe, le modèle peut produire des taux d'alerte différents. Le taux de faux positifs par groupe est pertinent pour les clients honnêtes, complété par rappel et taux de base.
7. Les contributions H2O sont en log-cotes et Orange sépare la variable catégorielle `nuit` en colonnes indicatrices. Harmoniser la classe, le cas et le contexte, convertir les unités avec prudence, et éviter de comparer directement des amplitudes de modèles différents.
8. Le garde-fou de concentration détecterait encore la fuite si elle porte un autre nom. Avec les importances du support, la part de `statut_enquete` est 0,754 / (0,754 + 0,285 + 0,056 + 0,046 + 0,045) ≈ 63,5 %, supérieure au seuil de 60 %.
9. Conserver le modèle et sa version de données, le dossier d'entrée, la prédiction, les contributions SHAP, le seuil, le code et les versions de bibliothèques, ainsi que la fiche modèle et les journaux MLflow.

## Partie B

Le workflow Orange est `workflows/explication-tp8.ows` (résultats et captures détaillés dans `resultats_locaux.md`, étape 12 : Feature Importance identique au support, Mme Benali à 0,78 au lieu de 0,91, même diagnostic montant et nuit). Le script H2O de la fiche est dans `src/h2o_xai.py`. Les exécutions Prefect (modèle normal accepté et modèle avec fuite refusé) dépendent du serveur local et des artefacts produits par les étapes précédentes. Le journal MLflow est configuré dans `artifacts/mlflow/` pour garder ses écritures dans le dossier du TP (`tp08`).
