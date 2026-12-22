# TP 9 — Résultats obtenus sur ce poste (25 et 26/11/2026)

Outils : Docker 29.8.2 (Docker Desktop, VM limitée à 3,7 Go), kubectl v1.36.1, kind v0.33.0 (installé avec winget).

## Partie A — fait

| Étape | Résultat observé |
|---|---|
| 1 — premiers conteneurs | `Python 3.12.16` dans le conteneur ; `Bonjour depuis un conteneur` ; `essai` en `Exited (0)` puis supprimé |
| 6 — build `fraude-api:1.0` | `[4/6] RUN pip install` : 125,3 s ; image `490795581ffc`, 691 Mo sur disque, 157 Mo de contenu |
| 7 — test | `{"statut":"ok","version":"1.0","hote":"2b5285fa58af"}` ; `/predict` Mme Benali : `{"fraude":true,"probabilite":0.6738,...}` ; requête sans `nuit` → **422** ; `/docs` → 200 |
| 8 — observation | logs uvicorn (200, 200, 200, 422) ; `sklearn 1.9.1` dans le conteneur ; `/app` = api, models, requirements.txt ; 197 Mo de RAM, 0,3 % CPU ; stop → `Exited (0)` → rm |
| 9 — bon ordre après modification | `CACHED [3/6] COPY requirements.txt`, `CACHED [4/6] RUN pip install`, `[5/6] COPY api/` 0,6 s → **5,5 s** au total |
| 9 — mauvais ordre après modification | `COPY . .` invalide le cache : `[4/4] RUN pip install` 96,4 s + export 52,3 s → **152,1 s** au total |
| 10 — transport | `docker save` → `fraude-api-1.0.tar` de **150 Mo** ; `docker rmi` puis `docker load` → même ID `490795581ffc` avant et après |

Le port 8000 de la machine est occupé par le cluster Airbyte (`airbyte-abctl-control-plane`, `0.0.0.0:8000->80`) : le conteneur a été publié avec `-p 8001:8000` et testé sur http://localhost:8001.

**Cohérence :** la probabilité vaut 0,6738 sur la machine (`.venv`) et dans Docker. Ce n'est pas le 0,8899 du support parce que `models/model.pkl` n'est pas la même instance de forêt que celle du support (même écart qu'au TP 8, F1 identique 0,8636). Le point vérifié est que la valeur est identique d'un environnement à l'autre.

## Partie B — fait

| Étape | Résultat observé |
|---|---|
| 11 — cluster | `kind create cluster --name tp-mlops` : nœud `Ready`, Kubernetes v1.37.0 |
| 12 — chargement | `kind load docker-image fraude-api:1.0` |
| 13 — Deployment et Service | 2 pods `0/1` puis `1/1` (événement « Readiness probe failed » pendant le démarrage) ; Service ClusterIP 10.96.83.102:80 |
| 14 — appel | `port-forward 8080:80` ; `/health` ok ; Mme Benali **0,6738** |
| 15 — répartition | 44 / 46 réponses sur les 2 pods, 0 erreur |
| 16 — 4 pods | 4 pods prêts en ~20 s ; 9 / 12 / 14 / 10 réponses, 0 erreur |
| 17 — auto-réparation | pod `6ljtz` supprimé → `rkszr` créé aussitôt, `1/1` ~20 s plus tard ; retour à 2 répliques |
| 18 — mise à jour 2.0 | v1.0 et v2.0 répondent ensemble ; 317 réponses, **1 erreur** (14:23:00, pendant le démarrage du pod 2.0) |
| 19 — version 2.1 en panne | `rollout status` : timeout ; pod 2.1 `0/1` avec 2 redémarrages ; `FileNotFoundError: models/modele.pkl` ; client : uniquement v2.0, 189 réponses, 0 erreur après le lancement de la 2.1 ; `rollout undo` → révisions 1, 3, 4 |
| 20 — nettoyage | `kubectl delete -f k8s/`, `kind delete cluster`, `docker rmi fraude-api:2.0 fraude-api:2.1` ; l'archive `.tar` avait déjà été supprimée ; `api/main.py` remis à l'identique (VERSION 1.0, `model.pkl`) |

Remarques :

- Étape 19 : le client affiche 2 erreurs dans ses 4 premières secondes (10:45:11 à 10:45:15), avant la création de la version 2.1 (replicaset créé à 10:45:16). Ce sont les premières requêtes du pod client qui ont expiré au démarrage, pas un effet de la panne.
- Étape 19 : `kubectl logs` sur le pod 2.1 était vide parce que le conteneur redémarrait à cet instant ; le message d'erreur a été relevé en lançant la même image avec `docker run --rm fraude-api:2.1`.
- Le débit du client baisse à l'étape 19 (7 à 14 réponses par 2 s, contre 17 à 20 la veille) : la machine était plus chargée.

Blocages rencontrés : la machine a 7,8 Go de RAM (le support recommande 8 Go) et le disque C: était plein. Docker a cessé de répondre plusieurs fois (pendant un build, pendant `kind create cluster`, puis faute d'espace disque). Il a fallu arrêter le cluster Airbyte, vider des caches (pip, npm, fichiers temporaires, cache de build Docker) et libérer de l'espace avant de reprendre.
