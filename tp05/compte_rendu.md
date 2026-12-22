# TP 5 — Explorer les plateformes AutoML et low-code

**Objectif :** comparer au réglage manuel une recherche AutoML en code (FLAML) et deux plateformes low-code (Orange et KNIME), avec un tableau comparatif argumenté.

## Ce qui a été fait

- **Référence :** [`src/reference.py`](../src/reference.py) entraîne une régression logistique et obtient F1 = 0,7407.
- **FLAML :** [`src/automl.py`](../src/automl.py) lance trois budgets, journalisés dans MLflow (expérience `tp5-automl`) :

  | Exécution | Budget | Modèle retenu | F1 |
  |---|---|---|---|
  | flaml-10s | 10 s | XGBoost | 0,8359 |
  | flaml-60s | 60 s | LightGBM | 0,8636 |
  | flaml-120s | 120 s | LightGBM | 0,8636 |

  L'historique de la recherche est dans [`reports/flaml.log`](../reports/flaml.log). Il contient une ligne JSON par essai : modèle, hyperparamètres, perte de validation et temps. La recherche de 10 s y compte 6 essais, et le meilleur est l'essai 5 (XGBoost, perte de validation 0,176).
- **Orange :** le workflow [`workflow/fraude-tp5.ows`](../workflow/fraude-tp5.ows) enchaîne File, Data Sampler (75 %), Preprocess, cinq apprenants, Test and Score et Confusion Matrix. Le modèle est sauvegardé dans [`models/fraude-gb.pkcls`](../models/fraude-gb.pkcls) (320 Ko).
- **KNIME :** l'export complet est [`workflow/tp5-fraude.knwf`](../workflow/tp5-fraude.knwf). Il enchaîne CSV Reader, Number to String, Table Partitioner (75 %, stratifié), trois apprenants avec leurs prédicteurs et leurs Scorers, le composant AutoML et Workflow Writer. Le workflow de déploiement produit par AutoML est dans [`models/knime-automl/`](../models/knime-automl/) : préparation (valeurs manquantes, normalisation, filtre de colonnes) puis **XGBoost Predictor**.
- **Matrices des Scorers KNIME** (relues dans le fichier sauvegardé, 1 250 lignes de test) :

  | Modèle KNIME | Vrais négatifs | Fausses alertes | Fraudes manquées | Fraudes détectées | F1 |
  |---|---|---|---|---|---|
  | Logistic Regression | 1 080 | 28 | 35 | 107 | 0,773 |
  | Random Forest | 1 105 | 3 | 129 | 13 | 0,165 |
  | Gradient Boosted Trees | 1 097 | 11 | 89 | 53 | 0,515 |

- **Tableau comparatif :** [`reports/comparatif.md`](../reports/comparatif.md).

**Ce qui manque :** les captures d'écran d'Orange (Test and Score avant et après amélioration, matrice de confusion) et de KNIME (les trois Scorers, la vue du composant AutoML) n'ont pas été gardées. Orange a depuis été désinstallé du poste. Les F1 d'Orange cités ci-dessous viennent de l'énoncé.

## Réponses aux questions

**1. kNN : 0,904 d'exactitude mais 0,478 de F1, puis 0,780 après normalisation.**
- **L'exactitude est trompeuse quand les classes sont déséquilibrées :** il n'y a que 11,4 % de fraudes, donc un modèle qui répond toujours « pas de fraude » atteint déjà 0,886. Le kNN gagne à peine 2 points sur ce modèle trivial, alors qu'il rate six fraudes sur dix (rappel de 0,387). Le F1, qui combine la précision et le rappel sur la classe fraude, le montre tout de suite.
- **La normalisation corrige le calcul des distances :** le kNN classe un point selon ses voisins, au sens de la distance euclidienne. Sans normalisation, `montant`, qui varie de quelques dirhams à plusieurs milliers, écrase `anciennete` (0 à 119), `freq_24h` (environ 1 à 10) et surtout `nuit` (0 ou 1). Les voisins ne sont alors choisis que sur le montant. Une fois les variables ramenées à la même échelle, chacune compte dans la distance, et le F1 passe à 0,780.

**2. « Replicable training » et le MLOps.** Si le F1 change d'une exécution à l'autre sans que rien ne change, on ne sait plus si une amélioration vient d'un réglage ou du hasard.
- On ne peut pas comparer deux exécutions.
- On ne peut pas reproduire le modèle enregistré, ni l'expliquer lors d'un audit.
- Un test de non-régression ou un seuil de validation (TP 2) peut échouer ou passer par chance.

Il faut donc fixer toutes les graines :
- **KNIME :** l'option « Use static random seed » des apprenants et du Table Partitioner. Notre fichier contient bien des graines fixes, comme `seed = 1793308494337` pour la forêt.
- **scikit-learn :** `random_state=42` dans `train_test_split` et dans le modèle.
- **FLAML :** `seed=42`. Il faut aussi un budget en nombre d'essais (`max_iter`) plutôt qu'en secondes, comme dans `src/flaml_automl.py` au TP 6 : avec `time_budget`, le nombre d'essais dépend de la vitesse de la machine.

**3. Gradient Boosting d'Orange : 29 fraudes manquées, 15 fausses alertes.** Pour une banque, la **fraude manquée** coûte le plus cher :
- le montant est perdu, ou remboursé au client ;
- il s'y ajoutent les frais de rétrofacturation et la perte de confiance ;
- et le fraudeur peut recommencer.

Une **fausse alerte** coûte un appel de vérification, une carte bloquée quelques minutes et un peu d'agacement du client. Pour déplacer l'équilibre, on **abaisse le seuil de décision** : on déclare une fraude dès que la probabilité dépasse, par exemple, 0,3 au lieu de 0,5. On détecte ainsi plus de fraudes au prix de plus d'alertes. On peut aussi **pondérer les classes** (`class_weight`), ou choisir le seuil qui minimise le coût total, calculé avec le coût d'une fraude manquée et celui d'une alerte. Dans KNIME, notre régression logistique a le même profil : 35 fraudes manquées pour 28 fausses alertes.

**4. Le nœud Number to String dans KNIME.** Les apprenants de classification de KNIME exigent une cible **nominale** (une chaîne de caractères). Notre `fraude` vaut 0 ou 1 : KNIME la lit comme un entier, refuse de la proposer comme classe, et le nœud reste au rouge. Number to String convertit la seule colonne `fraude` en texte, et notre configuration ne convertit bien que celle-là. Dans **Orange**, le geste équivalent se fait dans le widget **File** : on donne à `fraude` le rôle **target** et le type **categorical**. Si on l'oublie, Orange traite le problème comme une **régression**. Il prédit alors un nombre entre 0 et 1, Test and Score affiche des MSE, RMSE et R² au lieu de CA et F1, et il n'y a pas de matrice de confusion.

**5. Le composant AutoML de KNIME comparé à FLAML.**

| | Composant AutoML de KNIME | FLAML |
|---|---|---|
| Ce qui est automatisé | la préparation (valeurs manquantes, normalisation, filtre de colonnes), plusieurs familles de modèles, le réglage des hyperparamètres par validation croisée, le choix du meilleur et la production d'un **workflow de déploiement** (préparation + modèle) | la recherche du modèle (LightGBM, XGBoost, forêts…) et de ses hyperparamètres dans un budget, avec un choix économe des essais |
| Ce qui reste à notre charge | la cible et la classe positive, les familles à exclure, la conversion Number to String, l'export, la mise en service (Business Hub, payant), le suivi des versions | la préparation, le découpage, le choix de la métrique, la journalisation (MLflow), la sérialisation et le service (code) |
| Trace de la recherche | la vue du composant (classement des modèles) et le workflow écrit par Workflow Writer, sans historique d'expériences | `reports/flaml.log` (une ligne JSON par essai : configuration, perte, temps), plus nos exécutions MLflow, versionnables et comparables |

**6. Versionner `fraude-tp5.ows`, `tp5-fraude.knwf` et `fraude-gb.pkcls`.**
- **`.ows` dans Git :** c'est du XML texte de 14 Ko, et ses différences sont lisibles. Seuls les réglages internes des widgets sont encodés.
- **`.knwf` et `.pkcls` avec DVC :** le `.knwf` est une archive zip binaire de 2,1 Mo, et le `.pkcls` est un modèle sérialisé (pickle) de 320 Ko. On fait `dvc add` puis on commite le `.dvc`, comme au TP 4. On note aussi la version d'Orange et de KNIME : un pickle ne se recharge de façon fiable qu'avec la même version.
- **Ce qui manque pour la production :** aucun des deux outils gratuits ne **sert** le modèle. Il n'y a pas de point d'accès REST, d'authentification, de registre avec alias, de surveillance, de montée en charge ni de retour arrière. Orange s'arrête au fichier `.pkcls`, qu'il faut charger dans du code Python et exposer soi-même (FastAPI, TP 10). Pour KNIME, l'exposition en service REST, la planification et le versionnage relèvent de **KNIME Business Hub**, l'offre serveur payante.

**7. Le manuel (0,8669) et FLAML (0,8636) battent Orange et KNIME : le low-code est-il remis en cause ?** Non. Ce TP ne mesure pas l'intérêt du low-code, mais l'écart entre des **réglages par défaut** et des réglages choisis. Les écarts de quelques centièmes ne sont pas significatifs (±0,025 en validation croisée, TP 2), et les protocoles de découpage diffèrent. Notre propre KNIME le confirme : avec les réglages par défaut, sa forêt n'obtient que 0,165, alors que la régression logistique atteint 0,773. Le low-code a deux défauts : il **cache** des choix qui pèsent lourd, et il industrialise mal (versionnage, automatisation, service). Nous le recommandons pour :
- **les analystes et le métier**, qui doivent explorer des données et construire une première référence sans coder ;
- **l'enseignement** et la **communication** : un workflow visuel s'explique à un décideur ;
- **le prototypage rapide** avant de passer au code.

Pour un modèle qui partira en production, on bascule vers le code (FLAML ou le réglage manuel), versionné et suivi dans MLflow.
