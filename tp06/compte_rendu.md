# TP 6 — Créer et déployer un modèle via une plateforme AutoML

**Objectif :** lancer une recherche AutoML reproductible sur une plateforme (H2O), journaliser et promouvoir le meilleur modèle dans MLflow, le servir en HTTP, mesurer sa latence, refaire la même chaîne avec FLAML, provoquer une panne contrôlée et comparer les approches sur plusieurs critères.

## Ce qui a été fait

- **H2O :** le serveur H2O tourne en Java (`java -jar h2o.jar`, port 54321). [`src/h2o_automl.py`](../src/h2o_automl.py) lance H2O AutoML avec `max_models=10`, `seed=42`, `exclude_algos=['DeepLearning']` et un tri sur l'AUC. Le modèle en tête est `StackedEnsemble_AllModels_1_AutoML_1_20261030_95522`, avec F1 = 0,8623 sur le test. Il est enregistré comme `fraude-h2o` v1, avec l'alias `production`, et servi sur le port 8100.
- **FLAML :** [`src/flaml_automl.py`](../src/flaml_automl.py) lance une recherche avec `max_iter=25` et `seed=42`. Le modèle retenu est un LightGBM, avec F1 = 0,8359. Il est enregistré comme `fraude-flaml` v1, avec l'alias `production`, et servi sur le port 8101. Le modèle sous-jacent est aussi sauvegardé dans [`models/model_flaml.pkl`](../models/model_flaml.pkl) (44 Ko).
- **Client :** [`src/client.py`](../src/client.py) envoie 50 appels sur un port donné et calcule la médiane et le 95e centile de la latence.
- **Panne contrôlée :** on a redémarré H2O pendant que le service du port 8100 tournait (voir la question 4).
- **Comparaison :** [`reports/tp6_comparaison.md`](../reports/tp6_comparaison.md).

| Critère | Manuel (TP 3) | H2O AutoML | FLAML |
|---|---|---|---|
| F1 sur le jeu de test | 0,8593 | 0,8623 | 0,8359 |
| Modèle retenu | forêt (600 arbres) | Stacked Ensemble | LightGBM |
| Latence médiane | 61 ms (sans HTTP) | 347 à 535 ms | 31 à 33 ms |
| Taille du modèle | 16,1 Mo | 5,11 Mo | 44 Ko |
| Dépendances en production | Python | Python + Java + serveur H2O | Python |
| Explicabilité | moyenne (forêt) | faible (ensemble de 10 modèles) | bonne (un seul modèle) |

**Précision sur la colonne « Manuel » :** le fichier `reports/tp6_comparaison.md` indique « forêt 300 », mais le F1 de 0,8593 et la taille de 16,1 Mo correspondent à la forêt de **600 arbres et de profondeur 20**. C'est le modèle produit par `dvc repro` au commit `fa48861`, sur les données v2. La forêt de 300 arbres et de profondeur 12 obtient 0,8636 sur ces mêmes données.

Capture : [registre MLflow avec `fraude-h2o` et `fraude-flaml`, alias `production`](captures/tp06_registre_h2o_flaml.png).

**Ce qui manque :** les captures de H2O Flow (classement, fiche d'un modèle) et les sorties brutes du client et de l'étape 7 n'ont pas été gardées. Le message d'erreur cité à la question 4 est celui de l'énoncé, qui correspond à ce que nous avons observé.

## Réponses aux questions

**1. Le Stacked Ensemble.** C'est un modèle à **deux niveaux**. Plusieurs modèles de base (GBM, XGBoost, forêts aléatoires, GLM…), entraînés par l'AutoML, prédisent chacun une probabilité. Un **méta-modèle**, en général un GLM, apprend ensuite à combiner ces prédictions, souvent mieux que le meilleur modèle seul. Pour expliquer à un client pourquoi sa carte a été bloquée, il n'y a plus un arbre ni des coefficients lisibles, mais une moyenne pondérée de dizaines de modèles, eux-mêmes composés de centaines d'arbres. Il faut alors des méthodes d'explication **après coup** (SHAP, LIME, TP 8), plus coûteuses et approximatives, pour une décision qui doit pourtant être justifiée (droit à l'explication, contestation). Le gain de F1 est faible (0,8623 contre 0,8593 pour la forêt, soit moins d'une fraude) et ne compense pas cette perte de lisibilité.

**2. Pourquoi fixer `max_models`, `seed` et exclure le Deep Learning ? Et `max_runtime_secs=60` ?**
- **Pour la reproductibilité.** Avec 10 modèles et une graine fixe, la même liste de modèles est entraînée dans le même ordre à chaque exécution. Le classement et le modèle en tête sont donc les mêmes, et le modèle enregistré peut être reconstruit. Le Deep Learning de H2O n'est **pas reproductible** par défaut (calcul multi-thread non déterministe), et il est le plus lent. Le budget est aussi borné, ce qui convient à notre PC.
- **Avec `max_runtime_secs=60`,** le nombre de modèles entraînés dépend de la **vitesse de la machine** et de sa charge du moment. Deux exécutions, ou deux postes, n'obtiennent ni le même classement ni le même modèle en tête. On perdrait la reproductibilité et la comparabilité : un résultat obtenu en séance ne pourrait pas être rejoué à l'identique par le binôme ni par la CI.

**3. Une latence H2O bien plus élevée que celle de FLAML.** Nous avons mesuré une médiane de 347 à 535 ms pour H2O, contre 31 à 33 ms pour FLAML, soit 11 à 17 fois plus. L'énoncé mentionne un facteur 50 environ. L'écart vient de l'**architecture**. Le modèle H2O vit dans la mémoire du serveur H2O, en Java. À chaque appel, MLflow convertit la requête en DataFrame pandas, l'envoie au serveur H2O sous forme de `H2OFrame` par son API REST, lance la prédiction, rapatrie le résultat et le reconvertit. Et le Stacked Ensemble évalue une dizaine de modèles. Le LightGBM de FLAML, lui, s'exécute **dans le même processus Python**, en quelques millisecondes. Pour **autoriser un paiement en temps réel**, où l'on dispose de quelques dizaines de millisecondes au plus, on choisit **FLAML** ou la forêt manuelle, pas H2O.

**4. Ce que révèle « Object … not found » à l'étape 7.** Après le redémarrage de H2O, le service du port 8100 répond toujours, mais avec une erreur 400 : `H2OKeyNotFoundArgumentException: Object 'StackedEnsemble_AllModels_1_AutoML_1_…' not found`. Le service MLflow n'est **pas autonome** : il ne contient qu'une **référence** vers un modèle chargé dans la mémoire du serveur H2O, un composant externe **qui garde un état**. Au redémarrage, cette mémoire est vidée, et le service pointe vers un objet qui n'existe plus. Il faut relancer `mlflow models serve` pour recharger le modèle. Le service FLAML (port 8101), autonome, n'est pas touché.

Pour détecter cette panne automatiquement (TP 7), on ne se contente pas de vérifier que le port répond, car il répond. Un flux Prefect planifié, ou un nœud de Node-RED, envoie toutes les minutes une **vraie prédiction** sur une transaction de référence. Il alerte si le code n'est pas 200, si la réponse ne contient pas `predictions`, ou si le taux d'erreur dépasse un seuil. Dans Kubernetes (TP 9), la même vérification sert de **sonde de disponibilité**.

**5. Quel modèle déployer, et selon quels critères ?** Le F1 ne départage pas vraiment les trois modèles : de 0,8359 à 0,8623, l'écart est du même ordre que la variabilité d'un découpage (±0,025, TP 2). Nous avons donc regardé :
- **la latence**, qui doit tenir dans le budget d'une autorisation de paiement ;
- **les dépendances** : Python seul, ou Java plus un serveur avec état ;
- **la robustesse** aux redémarrages ;
- **la taille**, qui détermine la mémoire nécessaire et le temps de démarrage d'un conteneur ;
- **l'explicabilité** ;
- **la reproductibilité** et le **coût** d'exploitation.

H2O est éliminé : il est 11 à 17 fois plus lent, il dépend d'un serveur Java avec état, et il est peu explicable. Entre FLAML et la forêt manuelle, nous avons déployé **la forêt** : c'est le meilleur F1 parmi les modèles en Python pur, sa latence est acceptable, et elle s'explique avec SHAP. C'est le `model.pkl` servi aux TP 9, 10 et 11. FLAML reste l'alternative si la latence ou la mémoire deviennent critiques (44 Ko contre 16 Mo).

**6. Que garder pour reconstruire le modèle H2O dans deux ans ?**
- **La version exacte de H2O :** le `h2o.jar` et le client Python de la même version. Un modèle binaire H2O ne se recharge qu'avec la version qui l'a créé.
- **La version de Java.**
- **Les données exactes :** l'empreinte DVC (`21e2037…`), plus le même découpage (`random_state=42`).
- **Le code et ses paramètres :** le commit de `src/h2o_automl.py`, avec `max_models=10`, `seed=42`, `exclude_algos=['DeepLearning']` et `sort_metric='AUC'`.
- **Le classement de l'AutoML et l'exécution MLflow** (paramètres, F1, modèle enregistré), pour vérifier qu'on retombe sur le même modèle.
- **Surtout, un export MOJO** (`aml.leader.download_mojo()`). Ce format est portable et se rejoue sans cluster H2O, avec une petite bibliothèque Java. Il ne dépend pas de la mémoire du serveur, ce qui supprime aussi la panne de la question 4. Notre rendu ne l'a pas fait : c'est l'amélioration à apporter.
