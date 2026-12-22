# TP 9 — Compte rendu

## Fichiers

Le service, le Dockerfile, les dépendances figées et les manifests sont dans `fraude-api/` (le modèle est copié depuis `models/model.pkl` dans `fraude-api/models/model.pkl`). Les sorties brutes sont jointes :

- `resultats_locaux.md` : détail des étapes 1 à 20 sur ce poste ;
- `sortie_etapes_11_17.txt` : cluster, Deployment, Service, appel du service, répartition, 4 pods, auto-réparation ;
- `sortie_client_etape18.txt` : client pendant la mise à jour 1.0 → 2.0 ;
- `sortie_etape19.txt` : version 2.1 en panne, retour arrière et client.

## Réponses

1. Une image est un modèle immuable empaqueté ; un conteneur est une instance lancée de cette image (étape 1 : `essai` passe en `Exited (0)` puis est supprimé, l'image reste). Après une modification de `api/main.py`, il faut reconstruire l'image (`docker build`), puis relancer un conteneur à partir de la nouvelle image (ou déployer un nouveau tag sur Kubernetes).
2. `==` fixe les versions pour qu'une installation ultérieure ne change pas le comportement. Sans version, pip installerait la dernière scikit-learn : le pickle entraîné avec la 1.9.1 pourrait ne plus se charger ou donner des résultats différents.
3. Mesures sur ce poste après modification du code : **5,5 s** avec le Dockerfile du cours, contre **152,1 s** avec le Dockerfile mal ordonné (dont 96,4 s de `pip install`). Chaque instruction crée une couche, réutilisée tant que ses entrées n'ont pas changé. Le bon Dockerfile copie `requirements.txt` et installe les dépendances avant de copier le code : la couche `pip install` reste en cache quand seul le code change. Le mauvais copie tout avant l'installation : toute modification invalide la couche `pip install` et celles qui suivent.
4. `RUN` s'exécute pendant la construction et crée une couche ; `CMD` définit le processus lancé au démarrage du conteneur. `--host 0.0.0.0` fait écouter uvicorn sur toutes les interfaces du conteneur (sinon seulement sur son localhost, injoignable de l'extérieur). `EXPOSE 8000` ne fait que documenter le port : il faut le publier avec `-p` (ici `-p 8001:8000`, le 8000 de la machine étant pris par Airbyte) ou passer par un Service Kubernetes.
5. Le Deployment maintient le nombre souhaité de pods (et gère les mises à jour) ; le Service donne un nom et une adresse stables (`fraude-api`, 10.96.83.102) et répartit les requêtes entre les pods. L'étiquette `app: fraude-api` relie les deux : le Service envoie le trafic aux pods qui la portent. Avec un selector `app: fraude`, le Service ne trouverait aucun pod : aucun endpoint, toutes les requêtes échoueraient.
6. Un pod est `0/1` tant que sa readinessProbe (`/health`) échoue pendant le démarrage d'uvicorn (« Readiness probe failed: connection refused » dans les événements), puis `1/1`. À l'étape 19, le pod 2.1 n'a jamais été prêt (`0/1`, redémarrages en boucle) : il n'a reçu aucune requête et le client a vu uniquement `v2.0`, avec 0 erreur après le lancement de la 2.1. Sans readinessProbe, le pod 2.1 aurait été ajouté au Service dès son démarrage et les requêtes qui lui étaient envoyées auraient échoué.
7. Étape 18 : **1 erreur sur 318 requêtes** (317 réponses) pendant les 40 s du client. Le support annonce 0. L'erreur est survenue entre 14:22:58 et 14:23:00, pendant le démarrage du pod 2.0 et avant qu'il ne réponde ; sur cet intervalle, une seule requête a abouti, signe d'une machine saturée (7,8 Go de RAM, Docker limité à 3,7 Go). `preStop` fait attendre le pod qui va être retiré quelques secondes avant son arrêt : le Service a le temps de cesser de lui envoyer du trafic et les requêtes en cours se terminent.
8. Tableau ci-dessous.

| Avantage | Mesure obtenue |
|---|---|
| Cohérence | Mme Benali : **0,6738** sur la machine, dans Docker et dans Kubernetes (le support donne 0,8899 : `models/model.pkl` n'est pas la même instance de forêt, même écart qu'au TP 8 ; la valeur est identique dans les trois environnements) |
| Portabilité | `docker save` → archive de 150 Mo ; après `docker rmi` puis `docker load`, même identifiant d'image `490795581ffc` |
| Évolutivité | 2 pods : 44 / 46 réponses ; 4 pods : 9 / 12 / 14 / 10 réponses, 0 erreur ; pod supprimé recréé automatiquement (`rkszr`, prêt en ~20 s) |

## Résultats mesurés

| Mesure | Valeur locale |
|---|---|
| Build initial de l'image | `pip install` 125,3 s ; image 691 Mo (157 Mo de contenu) |
| Rebuild bon ordre | 5,5 s (couche pip en cache) |
| Rebuild mauvais ordre | 152,1 s (pip réinstallé) |
| Taille de l'image exportée | 150 Mo ; même ID `490795581ffc` après `docker load` |
| Prédiction Mme Benali | 0,6738 sur la machine, dans Docker (port 8001) et dans Kubernetes (port-forward 8080) |
| Mise à jour 1.0 → 2.0 (étape 18) | v1.0 et v2.0 répondent ensemble ; 317 réponses, 1 erreur |
| Version 2.1 en panne (étape 19) | pod 2.1 `0/1`, `FileNotFoundError: models/modele.pkl` ; client : uniquement v2.0, 189 réponses, 0 erreur après le lancement de la 2.1 ; `rollout undo` → révisions 1, 3, 4 |
| Nettoyage (étape 20) | Deployment, Service et cluster supprimés ; images 2.0 et 2.1 supprimées ; `fraude-api:1.0` et le dossier `fraude-api` conservés pour les TP 10 et 12 |
