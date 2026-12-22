# TP 11 — Applications web et mobile pour le modèle

Parcours mobile choisi : **React Native (Expo)**, testé dans le navigateur. Toutes les sorties ont été obtenues réellement sur le poste (Windows 11, Python 3.11.8, Node.js 26.13.1, Docker 29.8.2). Les sorties texte de chaque étape sont dans [sorties/](sorties/), les captures dans [captures/](captures/), et les tableaux remplis dans [bilan-tp11.md](bilan-tp11.md).

## Adaptations à la machine

| Point | Support | Ici | Raison |
|---|---|---|---|
| Probabilité de Mme Benali | 0,8899 | **0,6738** | `models/model.pkl` n'est pas la même instance de forêt (écart déjà noté aux TP 8, 9 et 10). La valeur est identique partout : Flask, Django, application mobile, uvicorn et conteneur. |
| Port de l'API | 8000 | **8010** | Le port 8000 est occupé par un autre conteneur Docker (Airbyte) dès que Docker tourne. Le port a changé dans `src/config.js`, `verifier_cors.py`, `API_URL` (dans `api/.env`, lu par Django) et `-p 8010:8000` pour le conteneur. Dans le conteneur, l'API écoute toujours sur 8000. |
| Parcours mobile | au choix | **React Native** | Google Chrome n'est pas installé, alors que le parcours Flutter web en a besoin. L'application React Native a été ouverte dans Brave, le navigateur du poste. |
| Django | 6.1.3 | **5.2.20** | Django 6 demande Python 3.12, et le `.venv` du projet est en Python 3.11. Rien ne change pour le TP. |
| Compte d'administration | saisi au clavier | `createsuperuser --noinput` | Compte `prof` créé sans saisie interactive, avec un mot de passe aléatoire. |
| Captures | à la main | [captures/capturer.py](captures/capturer.py) | Captures prises avec Brave, piloté par Playwright sans fenêtre. Le script remplit les formulaires comme un utilisateur. |
| Test 8 (mode avion) | téléphone | non joué | Pas de téléphone : le parcours a été joué dans le navigateur. |

## Résultats par étape

| Étape | Résultat |
|---|---|
| 1-2 — API et CORS | Au démarrage : `origines web autorisees (CORS) : ['http://localhost:8081', 'http://localhost:8082']`. Mme Benali : 200 et 0,6738. `verifier_cors.py` : 8081 et 8082 → 200 autorisée, 9999 → 400 REFUSÉE. |
| 3 — Contrat et adresse | Contrat relevé dans le bilan (bornes lues dans `/openapi.json`). Adresse wifi `10.22.58.111` : `/health` → 200. |
| 4 — Flask v1 | Benali : Fraude probable 0.6738. **-5 : « Transaction normale : probabilite 0.0011 »**, un verdict absurde. `abc` : « Tous les champs doivent etre des nombres. » |
| 5 — Flask v2 | Benali : 0.6738. -5 : **« Valeur hors bornes : montant »**. |
| 6-8 — Django | `check` sans problème ; `makemigrations` → `0001_initial.py` (Create model Verification) ; `migrate` OK ; compte `prof` créé. |
| 9 — Tests Django | Benali : 0,6738, référence 84e4285f. -5 : « Assurez-vous que cette valeur est supérieure ou égale à 0.01. » (250, 84, 1, jour) : 0,0 ; (12000, 2, 15, nuit) : 1,0. API arrêtée : « Service de prediction indisponible, reessayez plus tard. » Les 3 références sont dans le journal et dans l'administration ; le test -5 n'est dans aucun des deux. |
| 12 — Couche service | Les 5 cas donnent les messages attendus : 0,6738 / « Donnees saisies invalides. » / « Application non autorisee. » / « Pas de connexion au service. » (6 ms) / « Le service ne repond pas, reessayez. » (3 089 ms). |
| 13-14 — Écran | Les 4 états sont capturés : formulaire, chargement (bouton grisé avec indicateur), résultat (0,6738 et référence 632a5ec1) et erreur (-5). Le journal montre `OPTIONS /v1/predict 200` puis `prediction id=632a5ec1`. |
| 15 — Conteneur | `fraude-api:tp11` construite (couches réutilisées du TP 10) ; `fraude-tp11 Up … 0.0.0.0:8010->8000/tcp` ; 200 et 0,6738. Application et Django fonctionnent sans aucune modification. |
| 16 — Trace | Application : `dccc8197` ; Django : `cd1107cc`. Les deux sont dans `docker logs fraude-tp11` ; la ligne `OPTIONS` n'existe que pour l'application web. |
| 17 — Plan de tests | 7 tests sur 8 joués, tous conformes (détail dans le bilan). Test 6 : la console affiche « … has been blocked by CORS policy: Response to preflight request doesn't pass access control check … », et le journal montre `origines … : AUCUNE` et `OPTIONS … 400 Bad Request`. |

## Réponses aux questions

**1. Montant -5 avec Flask v1.** Le modèle ne fait que calculer : il reçoit quatre nombres et renvoie une probabilité. Il n'a aucune notion de ce qu'est un montant possible, et une forêt aléatoire range simplement -5 du côté des « petits montants », d'où « Transaction normale ». Le seul contrôle de la version 1 était « est-ce un nombre ? ». Les données sont maintenant vérifiées à quatre endroits :
- dans le site Flask v2 (`BORNES`, avant `predict_proba`) ;
- dans le formulaire Django (`min_value`, `max_value`), et même dans le navigateur grâce aux attributs `min` et `max` générés ;
- dans l'API (schéma Pydantic `Transaction` : bornes et `extra="forbid"`), dernier rempart pour tous les clients ;
- côté mobile, l'écran ne vérifie rien : la couche service transforme le 422 de l'API en « Donnees saisies invalides. ».

**2. Flask (modèle dans le site) contre Django (appel de l'API).** Avec Flask, chaque application embarque sa copie de `model.pkl` et ses vérifications. Une nouvelle version du modèle oblige à remplacer le fichier et à redéployer chaque site ou application, avec le risque que les copies divergent. Avec Django, le site ne connaît que le contrat : on déploie le nouveau modèle une seule fois dans l'API, et tous les clients (site, mobile, guichet) l'utilisent immédiatement. La version renvoyée (`version_modele`) indique laquelle a répondu. L'approche Flask évite un aller-retour réseau et marche sans l'API, mais elle ne passe pas à l'échelle quand il y a plusieurs clients.

**3. Rôle des fichiers Django.**
- `models.py` décrit la table `Verification` de la base.
- `forms.py` décrit les champs et leurs bornes, vérifiés par Django.
- `views.py` contient la fonction de la page : elle valide le formulaire, appelle l'API avec la clé et un délai, enregistre le résultat et rend le gabarit.
- `urls.py` associe chaque adresse à sa vue (`/` → `verifier`, `/admin/` → administration).
- `admin.py` affiche l'historique dans l'administration, avec ses colonnes et le filtre.

La base du site garde **les données du dossier** (montant, ancienneté, fréquence, nuit), la date, le verdict et la référence. Le journal de l'API ne garde que l'identifiant, la version, la probabilité et la durée. La raison : le site est l'application métier, qui a besoin de l'historique de ses clients et qui en est responsable (accès protégé par l'administration). L'API est un service partagé dont les journaux sont lus par beaucoup de monde (exploitation, supervision) : elle ne doit contenir aucune donnée personnelle. La référence `id_requete` relie les deux sans exposer les données.

**4. CORS.** CORS est une règle **du navigateur** : une page chargée depuis `http://localhost:8081` qui appelle `http://localhost:8010` fait un appel vers une autre origine. Le navigateur envoie d'abord une pré-vérification `OPTIONS` et ne laisse passer la réponse que si l'API autorise cette origine. Django appelle l'API de serveur à serveur (bibliothèque `requests`), et une application installée sur un téléphone fait un appel natif : aucun navigateur ne s'interpose, donc pas de CORS. Pour une nouvelle page sur le port 8090, on ajoute `http://localhost:8090` à `ORIGINES_WEB` dans `api/.env`, on **redémarre l'API** (ou le conteneur), et on vérifie avec `verifier_cors.py`. On ne modifie jamais l'application, et on ne met pas `"*"`.

**5. Adresses selon l'appareil.**
- Dans l'émulateur Android, `localhost` désigne l'émulateur lui-même, pas le poste.
- `10.0.2.2` est l'alias du poste vu depuis l'émulateur, et il n'existe que là. Dans Chrome, sur le poste, rien n'existe à cette adresse : l'appel attend jusqu'au délai puis échoue.
- `kIsWeb` vaut `true` quand l'application Flutter tourne dans un navigateur, et `config.dart` choisit alors `localhost` ; sinon il choisit `10.0.2.2`.
- Pour un vrai téléphone, on met l'adresse IP du poste sur le wifi, ici `http://10.22.58.111:8010` (vérifiée à l'étape 3), avec l'API lancée sur `--host 0.0.0.0` et le pare-feu ouvert.

**6. Tester la couche service d'abord.** Elle concentre toute la logique risquée : adresse, clé, délai, traduction des codes HTTP en messages. La tester sans écran est rapide et reproductible (`node essai.mjs` en quelques secondes), et isole les erreurs : si un cas échoue, on sait que c'est le service et non l'affichage. On obtient aussi les cinq messages exacts que l'écran affichera. Au cas 5, sans délai d'attente, `fetch` attendrait indéfiniment une réponse que le serveur muet n'envoie jamais. Le bouton resterait grisé avec l'indicateur qui tourne, sans message ni moyen de réessayer : l'application paraîtrait figée.

**7. Les quatre états de l'écran.**
1. Formulaire, en attente de saisie.
2. Chargement : bouton grisé avec l'indicateur.
3. Résultat : verdict, probabilité, version et référence.
4. Erreur : message clair.

Le bouton est désactivé pendant l'appel pour éviter les **doubles envois**. Un utilisateur impatient qui clique plusieurs fois créerait plusieurs prédictions (plusieurs lignes au journal ou à l'historique), consommerait sa limite de débit (429), et des réponses arrivées dans le désordre pourraient écraser l'affichage. L'état grisé montre aussi que la demande est en cours.

**8. Passage au conteneur sans toucher aux applications.** C'est le **contrat** qui l'a permis : même adresse et même port publiés (`-p 8010:8000`), mêmes routes (`/v1/predict`), même en-tête `X-API-Key`, même format JSON en entrée et en sortie. La configuration (clé et origines) est restée à l'extérieur, dans `.env`, fournie avec `--env-file` au lieu d'être écrite dans le code ou l'image. Les applications ne dépendent que de l'adresse et du contrat, pas de la façon dont l'API est lancée.

**9. La clé `cle-app-mobile-tp11`.** Elle reste secrète **dans Django**, car elle ne quitte jamais le serveur : lue dans `.env`, utilisée de serveur à serveur, invisible pour le navigateur. Dans l'application mobile, elle est écrite dans le code livré : n'importe qui peut la lire dans l'APK ou dans le JavaScript chargé par la page web (outils du navigateur). Elle identifie l'application, mais ne la protège pas. Pour une application grand public, il faut :
- authentifier les **utilisateurs** (OAuth2 ou OpenID Connect, avec des jetons JWT de courte durée), et non l'application ;
- faire passer l'application par un **back-end** (ou une passerelle d'API) qui détient les vraies clés ;
- ajouter une limite de débit par utilisateur et par IP, et éventuellement l'attestation de l'application (Play Integrity, App Attest).

**10. HTTP en clair refusé par Android.** Côté API, il faut la servir en **HTTPS** avec un certificat reconnu (Let's Encrypt, ou passerelle ou répartiteur de charge du fournisseur cloud), sur un nom de domaine. Côté application, il faut :
- remplacer l'adresse de `config.js` (ou `config.dart`) par `https://…` de production, plus jamais `localhost`, `10.0.2.2` ni une IP locale ;
- **retirer `android:usesCleartextTraffic="true"`** du manifeste, ajouté pour le TP, et garder seulement la permission Internet ;
- éventuellement épingler le certificat ;
- ne laisser dans l'application livrée aucune clé qui servirait de secret (question 9).

## Captures

| Demande | Fichiers |
|---|---|
| Site Flask (Benali, -5 en v1 puis en v2) | `captures/flask_1_benali.png`, `flask_2_moins5_v1.png`, `flask_3_moins5_v2.png` |
| Site Django (Benali, -5, API arrêtée) | `captures/django_1_benali.png`, `django_2_moins5.png`, `django_3_api_arretee.png` |
| Administration Django | `captures/django_4_admin.png` |
| Les quatre états de l'écran mobile | `captures/mobile_1_formulaire.png`, `mobile_2_chargement.png`, `mobile_3_resultat.png`, `mobile_4_erreur.png` |
| Plan de tests | `captures/plan_mobile_test1.png`, `test3`, `test4`, `test5`, `test6` |
| Trace référence / journal | [sorties/etape16_trace.txt](sorties/etape16_trace.txt) (texte du journal du conteneur) |
