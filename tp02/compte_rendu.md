# TP 2 — Mettre en œuvre un pipeline MLOps simple

**Objectif :** découper l'entraînement en trois étapes indépendantes, sortir tous les réglages dans `params.yaml`, orchestrer les étapes avec des exécutions MLflow parent et enfants, refuser automatiquement un modèle trop faible, et rendre le pipeline rejouable avec `mlflow run`.

## Schéma du pipeline

```mermaid
flowchart LR
    P[params.yaml] -.-> A & B & V
    D[(data/transactions.csv)] --> A[preparer.py]
    A -->|data/prepare/train.csv<br/>data/prepare/test.csv| B[entrainer.py]
    B -->|models/model.pkl| C[evaluer.py]
    A -->|test.csv| C
    C -->|reports/metrics.json<br/>reports/confusion.png| V{F1 >= seuil_f1 ?}
    V -->|oui| R[(Registre MLflow<br/>fraude-tp2)]
    V -->|non| X[exécution FAILED<br/>tag statut = refuse]
```

En texte, pour un affichage sans Mermaid :

```
params.yaml ─────────────┬──────────────┬──────────────────────┐
                         ▼              ▼                      ▼
transactions.csv ─► preparer.py ─► entrainer.py ─► evaluer.py ─► F1 >= 0,82 ?
                    train.csv      model.pkl       metrics.json    ├─ oui : log_model + registre fraude-tp2
                    test.csv ───────────────────►  confusion.png   └─ non : statut = refuse, code de sortie 1
                    └──────────── 3 exécutions enfants d'une exécution parente « pipeline » ────────────┘
```

Fichiers livrés, à la racine du dépôt : [`src/preparer.py`](../src/preparer.py), [`src/entrainer.py`](../src/entrainer.py), [`src/evaluer.py`](../src/evaluer.py), [`pipeline.py`](../pipeline.py), [`params.yaml`](../params.yaml) et [`MLproject`](../MLproject).

## Résultats (expérience `tp2-pipeline`)

| Exécution parente | max_depth | F1 | Précision | Rappel | Durée | Issue |
|---|---|---|---|---|---|---|
| pipeline (1re) | 12 | 0,8636 | 0,8769 | 0,8507 | 1,6 min | acceptée, `fraude-tp2` v1 |
| pipeline (garde-fou) | 2 | 0,2013 | 1,0000 | 0,1119 | 19,7 s | **refusée** : FAILED, tag `statut = refuse` |
| pipeline (rejouée) | 12 | 0,8636 | 0,8769 | 0,8507 | 57,1 s | acceptée, `fraude-tp2` v2 |

Chaque parent a trois enfants : `preparer`, `entrainer` et `evaluer`. Le F1 identique des deux exécutions acceptées montre que le pipeline est reproductible. Avec `max_depth = 2`, le modèle ne déclare presque aucune fraude (rappel de 0,11) : la règle de validation l'a bloqué avant le registre.

Captures :
- [Exécutions parentes et enfants, l'exécution refusée et les versions enregistrées](captures/tp02_executions_parent_enfants.png)
- [Détail de l'exécution refusée](captures/tp02_execution_refusee.png)

**Défis (bonus) :** ils n'ont pas été tentés.

## Réponses aux questions

**1. Pourquoi l'entraînement ne refait-il jamais le découpage ?** Le découpage appartient à une seule étape, `preparer`, qui écrit `train.csv` et `test.csv`. Si `entrainer` redécoupait lui-même, rien ne garantirait qu'il utilise les mêmes lignes de test que `evaluer`. Une partie du test pourrait alors servir à l'apprentissage (fuite de données) et gonfler le F1. Une seule étape propriétaire du découpage, avec des fichiers intermédiaires, assure que toutes les étapes travaillent sur la même partition. Cela permet aussi de rejouer l'entraînement sans refaire la préparation (ce que DVC exploite au TP 4).

**2. Intérêt des exécutions parent et enfants.**
- **Lisibilité :** une exécution parente correspond à un passage du pipeline, et l'interface regroupe ses étapes (voir la capture).
- **Diagnostic :** on voit quelle étape a échoué ou a été lente. Chez nous, `preparer` a pris 27,4 s au premier passage contre 3,2 s ensuite.
- **Comparaison :** les paramètres et les métriques globales sont sur le parent, ce qui permet de comparer des pipelines entiers.
- **Traçabilité :** le modèle enregistré est rattaché au parent, donc à tout le contexte qui l'a produit.

Une exécution unique mélangerait tout et cacherait l'étape en cause en cas de problème.

**3. Choisir le seuil de 0,82 dans un vrai projet.**
- **Le minimum, c'est le modèle en production :** on ne promeut jamais un modèle moins bon que celui qui tourne déjà. Il faut aussi battre une référence simple : ici, la régression logistique obtient F1 = 0,7407.
- **Le seuil vient du coût métier :** combien coûte une fraude manquée, combien coûte une fausse alerte, et quel taux de détection minimal le métier exige. On fixe souvent un rappel minimal en plus du F1.
- **Il doit tenir compte de l'incertitude :** sur 134 fraudes de test, le F1 fluctue d'environ ±0,025 (voir la question 6). Le seuil doit donc s'appuyer sur une validation croisée ou un intervalle de confiance, pas sur un seul découpage.
- **Il est validé avec le métier et versionné** dans `params.yaml`, comme ici.

**4. Deux `params.yaml` différents, non versionnés.**
- **Les métriques ne sont plus comparables :** les deux étudiants obtiennent des résultats différents sans savoir pourquoi, et chacun croit que c'est le code de l'autre.
- **Le modèle enregistré n'est plus traçable :** on ne sait plus avec quels réglages il a été produit. MLflow journalise bien les paramètres sur le parent, mais pas le fichier lui-même, ni le commit qui l'accompagne.
- **Personne ne peut rejouer le pipeline :** `mlflow run .` donne un résultat différent selon la machine.

Il faut donc versionner `params.yaml` dans Git, et l'inclure dans les dépendances de DVC (TP 4).

**5. L'étape la plus coûteuse sur un vrai jeu de données.** C'est l'**entraînement**, surtout avec une recherche d'hyperparamètres : son coût croît avec le nombre de lignes, d'arbres et d'essais. Sur des données brutes volumineuses, la **préparation** (jointures, nettoyage) peut aussi dominer. Chez nous, tout dure quelques secondes, mais le premier passage montre déjà l'écart : `preparer` 27,4 s et `entrainer` 14,7 s à froid, contre 3,2 s et 5,0 s ensuite. Il en découle trois choses :
- ne rejouer que les étapes dont les entrées ont changé, grâce au cache (DVC, TP 4) ;
- conserver les sorties intermédiaires ;
- prévoir des ressources dédiées et planifier les exécutions (TP 7).

**6. `stratify` fait passer le F1 de 0,8636 à 0,7849 : le modèle est-il moins bon ?** Non. On ne mesure plus sur le même échantillon de test. Nous avons vérifié avec le même modèle (300 arbres, profondeur 12) :

| Découpage | Fraudes dans le test | F1 |
|---|---|---|
| sans `stratify` (`random_state=42`) | 134 / 1 250 | 0,8636 |
| avec `stratify=df['fraude']` | 142 / 1 250 | 0,7849 |
| validation croisée stratifiée, 5 plis | environ 114 par pli | 0,853 · 0,802 · 0,845 · 0,818 · 0,788 → **0,821 ± 0,025** |

Avec `stratify`, d'autres lignes tombent dans le test, dont huit fraudes de plus, peut-être plus difficiles. Le F1 d'un même modèle varie de 0,788 à 0,853 selon le découpage. Les deux valeurs sont donc dans la dispersion normale. Un seul découpage mesure **le modèle et la chance du tirage** en même temps. Pour comparer deux modèles, il faut les évaluer sur le **même** jeu de test, ou bien utiliser une validation croisée et comparer des moyennes avec leur écart-type. Le découpage stratifié est d'ailleurs le plus juste, puisqu'il garde dans le test les 11,4 % de fraudes de la population. Mesure : [`sorties/q6_stratify.txt`](sorties/q6_stratify.txt).
