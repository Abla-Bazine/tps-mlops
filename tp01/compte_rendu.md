# TP 1 — Découvrir la boîte à outils MLOps

**Objectif :** installer l'environnement, lancer un serveur MLflow, journaliser et comparer cinq entraînements d'une forêt aléatoire de détection de fraude, enregistrer le meilleur modèle dans le registre avec un alias, et rejouer le tout par un script.

## Ce qui a été fait

- **Données :** `donnees.py` génère `data/transactions.csv` avec une graine fixe : 5 000 transactions, 4 variables (`montant`, `anciennete`, `freq_24h`, `nuit`) et la cible `fraude`. Il y a 568 fraudes, soit 11,4 %.
- **Serveur MLflow :** `mlflow server --backend-store-uri sqlite:///mlflow.db --port 5000`. Les artefacts sont dans `mlartifacts/`.
- **Entraînement :** [`src/train.py`](../src/train.py) entraîne une forêt aléatoire avec `mlflow.sklearn.autolog()` et ajoute la métrique `f1_test`, mesurée sur 25 % des données mises de côté (`random_state=42`).
- **Script d'automatisation :** [`run_tp1.ps1`](../run_tp1.ps1) (PowerShell) et [`run_tp1.sh`](../run_tp1.sh) (bash) régénèrent les données et lancent les cinq configurations.
- **Registre :** l'exécution `rf-600-24` a été enregistrée comme modèle `fraude-tp1`, version 1, avec l'alias `production`.

## Résultats (expérience `tp1-decouverte`)

| Exécution | n_estimators | max_depth | F1 test | Exactitude sur l'apprentissage | Durée | Taille du modèle |
|---|---|---|---|---|---|---|
| rf-100-4 | 100 | 4 | 0,6634 | 0,943 | 15,8 s | 0,3 Mo |
| rf-200-8 | 200 | 8 | 0,8549 | 0,987 | 13,3 s | 3,3 Mo |
| rf-300-12 | 300 | 12 | 0,8636 | 1,000 | 13,5 s | 7,7 Mo |
| rf-500-16 | 500 | 16 | **0,8669** | 1,000 | 15,8 s | 13,3 Mo |
| rf-600-24 | 600 | 24 | 0,8636 | 1,000 | 16,2 s | 16,0 Mo |

La durée est celle de l'exécution MLflow complète : entraînement, autolog et envoi du modèle. À partir de la profondeur 12, l'exactitude sur l'apprentissage vaut 1,000 : les arbres apprennent le jeu par cœur, et le F1 de test n'augmente plus.

Captures :
- [Comparaison des cinq exécutions](captures/tp01_comparaison_5_executions.png)
- [Modèle `fraude-tp1` dans le registre, avec l'alias `production`](captures/tp01_registre_fraude-tp1.png)

## Réponses aux questions

**1. Paramètre ou métrique.** Un **paramètre** est une entrée de l'exécution, fixée avant l'entraînement et écrite une seule fois : par exemple `max_depth = 12` ou `n_estimators = 300`. Une **métrique** est un résultat mesuré pendant ou après l'entraînement. Elle est numérique, on la compare entre exécutions, et elle peut être journalisée plusieurs fois (par exemple à chaque époque) : par exemple `f1_test = 0,8636`. On filtre et on trie les exécutions sur les métriques. Les paramètres expliquent pourquoi elles diffèrent.

**2. F1 proches, durées très différentes.** On promeut la plus rapide et la plus légère. Un écart de quelques millièmes de F1 n'est pas significatif sur ce jeu : le test contient 134 fraudes, et une seule fraude en plus ou en moins déplace le F1 d'environ 0,007. En validation croisée sur 5 plis, le F1 d'un même modèle varie de 0,788 à 0,853 (voir le TP 2, question 6). Chez nous, `rf-300-12` et `rf-600-24` ont exactement le même F1 (0,8636), mais le second est deux fois plus lourd (16,0 Mo contre 7,7 Mo), plus lent à entraîner (16,2 s contre 13,5 s), et il parcourt deux fois plus d'arbres, plus profonds, à chaque prédiction. Avec le recul, c'est `rf-300-12` qu'il aurait fallu promouvoir plutôt que `rf-600-24`. Même `rf-500-16` ne gagne que 0,003 de F1 (moins d'une fraude) pour un modèle 1,7 fois plus gros. À performance égale, on choisit le modèle le moins cher à servir.

**3. L'alias `production` plutôt que le numéro de version.** Le service charge `models:/fraude-tp1@production` et ne connaît donc pas le numéro de version. Pour promouvoir une nouvelle version, ou pour revenir en arrière, il suffit de déplacer l'alias dans le registre : on ne modifie pas le code, on ne le redéploie pas, et on ne risque pas d'oublier un fichier de configuration. Un numéro de version écrit en dur figerait le modèle servi. L'alias sépare la décision métier (quel modèle est en production) du code technique. Le TP 3 le démontre avec un retour arrière.

**4. Le fichier `.dvc`.** C'est un petit fichier texte YAML qui décrit le fichier de données sans le contenir. Voici celui de `data/transactions.csv` :

```yaml
outs:
- md5: 21e203794a21e494f757ce4d886c6265
  size: 86374
  hash: md5
  path: transactions.csv
```

Il contient l'empreinte MD5 du contenu, sa taille, l'algorithme utilisé et le chemin. Git versionne ce fichier de quelques lignes, et le CSV lui-même est rangé dans le cache DVC et dans le stockage distant. Git ne doit pas suivre le CSV pour trois raisons. Il garde chaque version de chaque fichier pour toujours, donc le dépôt grossit à chaque modification des données et chaque clone télécharge tout l'historique (le TP 4 le mesure). Les différences ligne à ligne n'ont pas de sens sur des données volumineuses ou binaires. Enfin, les hébergeurs refusent les gros fichiers (100 Mo maximum par fichier sur GitHub).

**5. Ce qu'il faudrait journaliser en plus pour être reproductible.**
- **Le commit Git du code** (`git rev-parse HEAD`) : `train.py` peut changer alors que les paramètres restent les mêmes.
- **La version exacte des données**, c'est-à-dire l'empreinte MD5 du fichier `.dvc` : le même nom de fichier peut cacher deux contenus différents, et c'est arrivé ici entre la v1 et la v2 des données.
- On peut ajouter **l'environnement** (versions de Python, scikit-learn et MLflow, ou un `requirements.txt` figé) et **les graines aléatoires** (`random_state` du découpage et du modèle).

Le TP 3 ajoute les deux premiers éléments comme tags de l'exécution.
