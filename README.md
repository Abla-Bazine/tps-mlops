# TP MLOps — Déploiement d'applications intelligentes

Rendu des **11 TP** du module, réalisés en binôme sur un même cas : la **détection de fraude bancaire** sur `data/transactions.csv` (5 000 transactions, 4 variables, 11,4 % de fraudes). On y suit tout le cycle de vie d'un modèle : suivi des expériences, pipeline, registre, versionnage des données, AutoML, orchestration, explicabilité, conteneurs, API sécurisée et applications web et mobile.

**Binôme :** *à compléter (noms, groupe)*

## Sommaire

| TP | Sujet | Compte rendu | Questions | Principaux livrables |
|---|---|---|---|---|
| 1 | Boîte à outils MLOps (MLflow, Git, DVC) | [tp01/compte_rendu.md](tp01/compte_rendu.md) | 5 / 5 | `src/train.py`, `run_tp1.ps1`, `run_tp1.sh`, captures MLflow |
| 2 | Pipeline simple (étapes, parent et enfants, garde-fou) | [tp02/compte_rendu.md](tp02/compte_rendu.md) | 6 / 6 | `src/preparer.py`, `entrainer.py`, `evaluer.py`, `pipeline.py`, `params.yaml`, `MLproject`, schéma |
| 3 | Modèles et artefacts dans MLflow (registre, alias, service HTTP) | [tp03/compte_rendu.md](tp03/compte_rendu.md) | 5 / 5 | `src/train_complet.py`, traces `curl`, captures |
| 4 | Versionnage des données et des expériences avec DVC | [tp04/compte_rendu.md](tp04/compte_rendu.md) | 5 / 5 | `dvc.yaml`, `dvc.lock`, `.dvc`, sorties `repro`, `exp show` et `pull` |
| 5 | AutoML et low-code (FLAML, Orange, KNIME) | [tp05/compte_rendu.md](tp05/compte_rendu.md) | 7 / 7 | `src/automl.py`, `reports/flaml.log`, `workflow/`, [`reports/comparatif.md`](reports/comparatif.md) |
| 6 | AutoML sur plateforme (H2O) et déploiement | [tp06/compte_rendu.md](tp06/compte_rendu.md) | 6 / 6 | `src/h2o_automl.py`, `flaml_automl.py`, `client.py`, `reports/tp6_comparaison.md` |
| 7 | Automatisation des workflows (Prefect, Node-RED) | [tp07/tp7_synthese.md](tp07/tp7_synthese.md) | 7 / 7 | `tp07/flow_mlops.py`, `tp07/flows.json`, `alertes.log` |
| 8 | Explicabilité et équité (SHAP, LIME, EBM, Fairlearn, Orange) | [tp08/compte_rendu.md](tp08/compte_rendu.md) | 9 / 9 | `tp08/src/`, `MODEL_CARD.md`, figures |
| 9 | Conteneurs et Kubernetes (Docker, kind) | [tp09/compte_rendu.md](tp09/compte_rendu.md) | 8 / 8 | `tp09/fraude-api/` (Dockerfile, manifestes `k8s/`), sorties |
| 10 | API REST du modèle, tests et sécurité | [tp10/compte_rendu.md](tp10/compte_rendu.md) | 9 / 9 | `tp10/api/`, `tests/`, `attaques/`, sorties |
| 11 | Applications web (Flask, Django) et mobile (Expo, Flutter) | [tp11/compte_rendu.md](tp11/compte_rendu.md) | 10 / 10 | `tp11/api/`, `web_flask/`, `web_django/`, `app_mobile/`, `app_fraude/`, captures |

## Organisation du dépôt

Les TP 1 à 6 s'enchaînent dans **le même espace de travail**, à la racine, comme le demandent les énoncés : chaque TP reprend le code et les données du précédent. Les dossiers `tp01/` à `tp06/` contiennent les comptes rendus, les captures et les sorties de commandes. Les TP 7 à 11 sont rangés dans leur propre dossier.

```
.
├── data/transactions.csv(.dvc)   jeu de données (version 2, empreinte MD5 21e20379…)
├── src/                          code des TP 1 à 6
├── pipeline.py, MLproject        TP 2
├── params.yaml, dvc.yaml, dvc.lock, .dvc/config   TP 2 et 4
├── run_tp1.ps1, run_tp1.sh       TP 1
├── mlflow.db                     historique MLflow des TP 1 à 6 (exécutions, registre, alias)
├── reports/                      métriques, matrice de confusion, flaml.log, comparatifs des TP 5 et 6
├── models/                       modèles Orange (.pkcls), FLAML, workflow de déploiement KNIME
├── workflow/                     workflow Orange (.ows) et export KNIME (.knwf) du TP 5
├── tp01/ … tp06/                 comptes rendus, captures, sorties
└── tp07/ … tp11/                 un dossier par TP
```

## Rejouer les TP

```powershell
python -m venv .venv; .venv\Scripts\Activate.ps1
pip install -r requirements.txt
mlflow server --backend-store-uri sqlite:///mlflow.db --port 5000   # dans un terminal à part
python src/train.py 300 12          # TP 1
python pipeline.py                  # TP 2  (ou : mlflow run . --env-manager local)
dvc repro                           # TP 4
```

- **Données :** le stockage DVC du binôme était un dossier local (`C:\dvcstore`) et n'est pas accessible depuis ce dépôt. Le fichier `data/transactions.csv` (86 Ko) est donc fourni directement, avec son `.dvc`. L'empreinte MD5 permet de vérifier qu'il s'agit bien de la version 2.
- **TP 10 :** copier `tp10/.env.example` en `tp10/.env` et y mettre une clé aléatoire. Le certificat HTTPS se régénère avec `python -m trustme -d certs`, depuis `tp10/`.
- **TP 11 :** copier `tp11/api/.env.example` en `tp11/api/.env`. Les dépendances de l'appli mobile se réinstallent avec `npm install` dans `tp11/app_mobile/`, et celles de l'appli Flutter avec `flutter pub get`. Le site Django lit `DJANGO_SECRET_KEY` dans l'environnement.

## Ce qui n'est pas dans le dépôt, et pourquoi

| Élément | Raison |
|---|---|
| Fichiers `.env`, certificats et clé privée TLS du TP 10 | **secrets** : à recréer localement (voir ci-dessus) |
| `mlartifacts/` (≈ 140 Mo) | modèles MLflow volumineux et régénérables. Les exécutions restent décrites dans `mlflow.db` |
| `models/model.pkl`, `data/prepare/` à la racine | sorties de `dvc repro` |
| `node_modules/`, `.dart_tool/`, `db.sqlite3` | dépendances et bases locales régénérables |
| Énoncés PDF des TP | supports de cours de l'enseignant, non republiés |
| Historique Git de travail (≈ 530 Mo) | des modèles y avaient été commités dès le premier commit (voir le TP 4, question 1). Le rendu est publié dans un dépôt neuf |

## Notes sur ce rendu

- **TP 3 et TP 4 rejoués le 22/12/2026.** L'expérience `tp3-registre` n'avait pas été conservée dans `mlflow.db`, et les sorties DVC de la séance n'avaient pas été gardées. Les deux TP ont été rejoués sur le même poste, avec les mêmes scripts. Les F1 retrouvés sont identiques à ceux de la séance et de l'énoncé.
- **Captures d'interfaces graphiques non conservées :** Orange et KNIME (TP 5), H2O Flow et la sortie du client (TP 6), tableau de bord Prefect et Node-RED (TP 7). Les résultats correspondants sont donnés en texte dans les comptes rendus, tirés des fichiers sauvegardés quand c'était possible (par exemple les matrices des Scorers KNIME relues dans le `.knwf`).
- **Défis bonus du TP 2 :** non tentés.
- **Clé `cle-app-mobile-tp11` :** c'est la clé de démonstration imposée par l'énoncé du TP 11. Elle est volontairement visible dans l'appli mobile, et le compte rendu explique pourquoi une clé embarquée ne protège rien (question 9).
