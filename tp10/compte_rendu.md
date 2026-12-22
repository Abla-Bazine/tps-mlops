# TP 10 — Construire, déployer et sécuriser l'API REST du modèle

Toutes les sorties citées ont été obtenues réellement sur la machine (Windows 11, Python 3.11.8, scikit-learn 1.9.1, Docker 29.8.2). Elles sont enregistrées dans le dossier [sorties/](sorties/), un fichier par étape. Les mesures et le tableau de sécurité sont dans [bilan-tp10.md](bilan-tp10.md).

## Adaptations à la machine

| Point | Support | Ici | Raison |
|---|---|---|---|
| Probabilité de Mme Benali | 0,8899 | **0,6738** | `models/model.pkl` n'est pas la même instance de forêt (écart déjà documenté aux TP 8 et 9). La valeur est identique dans tous les environnements : Flask, FastAPI, API v1, version sécurisée et conteneur. Le test `test_prediction_benali` vérifie donc 0,6738, avec un commentaire. |
| Port de l'API (étapes 2 à 7) | 8000 | **8010** | Le port 8000 est occupé par un autre conteneur Docker (Airbyte). |
| Adresse des appels | `localhost` | **127.0.0.1** | Sous Windows, Python essaie d'abord `::1` (IPv6), où uvicorn n'écoute pas, et perd environ 2,2 s par connexion (mesuré : 3,4 s contre 1,2 s). Cela aurait faussé les mesures des étapes 6, 7 et 13. Le certificat trustme couvre `127.0.0.1`. |

## Résultats par étape

| Étape | Résultat obtenu |
|---|---|
| 2 — Flask / FastAPI | Dossier correct : 200 et 0,6738 pour les deux. `montant=abc` : Flask **500** avec une page HTML, FastAPI **422** en JSON (`loc: body, montant`, `float_parsing`). Flask affiche « This is a development server ». |
| 4 — Codes HTTP | `/health` 200 ; `/v1/model-info` 200 (4 variables) ; `/v1/predict` 200 ; `montant=-5` **422** (`greater_than`) ; `pays=MA` **422** (`extra_forbidden`) ; GET sur `/v1/predict` **405** ; `/predict` **404**. |
| 5 — Tests | `5 passed in 18.24s`. |
| 6 — Chargement unique | Chargé une fois : 7 req/s, médiane **124,9 ms**. Rechargé à chaque appel : 2 req/s, médiane **481,6 ms**. Rapport de 3,9. |
| 7 — Processus | 1 processus : **8 req/s**, médiane 2 478,9 ms. 2 processus : **17 req/s**, médiane 985,6 ms. Le terminal montre un processus parent et deux processus serveurs. |
| 8 — Terrain | Clé de 43 caractères dans `.env`, certificat trustme pour `localhost`, `127.0.0.1` et `::1`. Version sécurisée en HTTPS : 200. Brouillon avec `admin` : 200. |
| 9 — HTTPS | HTTP : l'espion lit `X-API-Key: admin` et le dossier JSON en clair. HTTPS : il ne voit que des octets (`16 03 01 02 00 …`, `17 03 03 …`), et le client reçoit pourtant sa réponse. |
| 10 — Clé d'API | Brouillon : `CLE TROUVEE en 11 essais : 'admin'`. Version sécurisée : 14 × 401, `echec`. |
| 11 — Secrets | `CLE_API = "admin"` est en dur dans le brouillon, `os.environ["API_KEY"]` dans la version sécurisée. Avertissement `SecretsUsedInArgOrEnv` à la construction. Image mauvaise : `docker history` et `printenv` donnent `k3y-ex3mple-2026`. Image sécurisée : aucune ligne, `printenv` vide, et `/app` ne contient ni `.env` ni `certs`. |
| 12 — Validation | Brouillon : montant négatif → 200 (0,0011), `nuit = 7` → 200 (0,6738), champ `role` → 200 ; montant gigantesque, texte et champ manquant → 500. Version sécurisée : **6 × 422**. |
| 13 — Débit | Brouillon : 100 × 200. Version sécurisée : **53 × 200 et 47 × 429**, puis un appel isolé reçoit 429. Il y a 53 et non 60 réponses 200 parce que 7 appels avaient déjà eu lieu dans la minute. |
| 14 — Erreurs | Brouillon avec `debug=True` : 500 de **4 822 caractères**, qui révèlent le chemin `…\tp10-api\api\brouillon.py` ligne 22, l'instruction fautive et les bibliothèques (anyio, fastapi, pandas, sklearn, starlette). Version sécurisée : 422 de 151 caractères. Brouillon corrigé avec `debug=False` : 500 de **21 caractères** (« Internal Server Error »). |
| 15 — Privilèges | `mauvais` : `whoami` → `root`, et `modele_pirate.pkl` est créé dans `models/`. `securisee` : `whoami` → `app`, `touch` → **Permission denied**. Le conteneur sécurisé, lancé avec `--env-file .env`, répond 200 (0,6738). |
| 16 — Journal | Brouillon : 110 lignes `cle=admin donnees={'montant': 1800, …}`. Version sécurisée : uniquement `prediction id=… version=1.0.0 proba=0.6738 duree_ms=…`, aucune ligne avec la clé, et des lignes 401 (14), 422 (7) et 429 (49) qui racontent l'attaque. |
| 17 — Nettoyage | Conteneurs `mauvais` et `securisee` supprimés, image `fraude-api:mauvais` supprimée. L'image `fraude-api:securisee` est conservée pour les TP 11 et 12. |

## Réponses aux questions

**1. Flask 500 contre FastAPI 422.** C'est le 422 de FastAPI qui aide le développeur de l'application cliente. Il dit que l'erreur vient de la requête (famille 4xx) et non du serveur, et il indique en JSON le champ fautif (`body → montant`), le type d'erreur (`float_parsing`) et la valeur reçue (`"abc"`). Le 500 de Flask, avec une page HTML générique, laisse croire à une panne du serveur et ne dit rien de ce qu'il faut corriger.

**2. 404, 405 et 422.**
- 404 : l'adresse n'existe pas. `/predict` a été remplacée par `/v1/predict`.
- 405 : l'adresse existe, mais pas avec cette méthode. `/v1/predict` n'accepte que POST, et on a envoyé un GET.
- 422 : l'adresse et la méthode sont bonnes, mais le contenu viole le schéma (montant ≤ 0, champ inconnu `pays`).

On va du plus grossier (où ?) au plus fin (quoi ?).

**3. Médianes de l'étape 6.** 124,9 ms pour le modèle chargé une fois, 481,6 ms pour le modèle rechargé à chaque appel : un rapport de **3,9**. Les cinq tests passent quand même avec `main_lent.py` parce qu'ils ne vérifient que la justesse (codes HTTP, probabilité, version), et le modèle rechargé donne exactement la même réponse. Seul un **test de performance** (ou de charge) l'aurait détecté, par exemple une assertion sur la latence médiane ou sur le p95 lancée avec `tests/charge.py`, comme on l'a fait ici.

**4. Débits de l'étape 7.** 8 req/s avec 1 processus, 17 req/s avec 2. Avec `--workers 2`, la limite de 60 requêtes par minute n'est **plus respectée exactement**. Le dictionnaire `appels` est en mémoire, propre à chaque processus. Chaque processus compte donc ses propres appels, et selon la répartition faite par le système, une même clé peut obtenir jusqu'à 2 × 60 = 120 réponses par minute. Il faut un compteur partagé (Redis) ou une passerelle placée devant l'API.

**5. Clé longue en HTTP.** Non. L'espion lit l'en-tête `X-API-Key` en entier, quelle que soit sa longueur : une clé de 43 caractères aléatoires aurait été volée dès le premier appel, exactement comme `admin`. La longueur protège contre la devinette (étape 10), pas contre l'écoute (étape 9). Il faut donc toujours combiner une **clé forte** et **HTTPS**.

**6. Essais illimités de clés.** Il faut limiter aussi les échecs, et pas seulement les appels authentifiés. On compte les 401 **par adresse IP** dans une fenêtre de temps, et au-delà d'un seuil, par exemple 10 échecs par minute, on répond 429 ou on bloque temporairement l'IP, avec une attente qui double à chaque nouvelle série d'échecs. En pratique, ce rôle revient souvent à une passerelle d'API ou à un outil comme fail2ban, avec une alerte déclenchée sur le nombre de 401.

**7. `.env` dans `.gitignore` et `.dockerignore`.** Ce sont deux canaux de fuite différents. `.gitignore` empêche la clé d'entrer dans le dépôt Git et son historique, que tous les collaborateurs (voire le public) peuvent lire. `.dockerignore` empêche `COPY` de l'embarquer dans l'image, qu'on pousse ensuite dans des registres. L'un ne protège pas de l'autre. En production, la clé vient d'un **coffre à secrets** (HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, Secret Kubernetes) et elle est injectée dans l'environnement au lancement du conteneur.

**8. Probabilité pour `nuit = 7`.** Une erreur 500 se voit : le client sait que la requête a échoué, et l'incident apparaît dans la supervision. Une probabilité renvoyée avec 200 est une **erreur silencieuse**. Le modèle n'a jamais vu `nuit = 7`, sa réponse n'a aucun sens, mais elle a l'air valide et sera utilisée pour décider (bloquer ou non une transaction) sans que personne ne s'en rende compte. Un attaquant peut aussi exploiter ces valeurs hors domaine pour sonder le modèle et faire passer une fraude.

**9. Code ou déploiement.**
- Assurées par le **code de l'API** : 2 (vérification de la clé avec `APIKeyHeader` et `compare_digest`), 3 (en partie : lecture de la clé dans l'environnement), 4 (validation par le schéma), 5 (limite de débit), 6 (pas de `debug`, erreurs 422 au lieu de traces), 8 (journal sans données personnelles).
- Assurées par le **déploiement** : 1 (HTTPS, via le certificat donné à uvicorn ou, en production, un proxy ou une passerelle), 3 (en partie : `.env` hors de Git et de l'image, coffre à secrets), 7 (conteneur lancé avec `USER app`).

La 5 relève aussi du déploiement dès qu'il y a plusieurs processus ou plusieurs répliques (question 4).

## Captures demandées

Les sorties texte correspondantes sont enregistrées ; il reste à les capturer à l'écran.

| Capture | Fichier |
|---|---|
| Flask et FastAPI avec `montant=abc` (étape 2) | [sorties/etape02_flask_vs_fastapi.txt](sorties/etape02_flask_vs_fastapi.txt) |
| Espion en HTTP et en HTTPS (étape 9) | [sorties/terminal4_espion_http.log](sorties/terminal4_espion_http.log), [sorties/terminal4_espion_https.log](sorties/terminal4_espion_https.log) |
| Dictionnaire sur les deux versions (étape 10) | [sorties/etape10_dictionnaire.txt](sorties/etape10_dictionnaire.txt) |
| `whoami` et `touch` dans les deux conteneurs (étape 15) | [sorties/etape15_conteneurs.txt](sorties/etape15_conteneurs.txt) |
