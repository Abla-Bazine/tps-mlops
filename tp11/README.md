# TP 11 - Projet fraude : modele + API REST + applications web et mobile

Sur ce poste, l'API ecoute sur le port 8010 au lieu de 8000 : le port 8000 est
occupe par un autre conteneur Docker (Airbyte). Partout ou le support ecrit 8000
pour l'API, lire 8010.

## API (dossier api/, port 8010)
    cd api
    uvicorn api.main:app --host 0.0.0.0 --port 8010 --env-file .env
ou dans un conteneur :
    docker build -t fraude-api:tp11 api
    docker run -d --name fraude-tp11 -p 8010:8000 --env-file api/.env fraude-api:tp11
Le fichier api/.env (non commite) contient :
    API_KEY=cle-app-mobile-tp11
    ORIGINES_WEB=http://localhost:8081,http://localhost:8082
    API_URL=http://127.0.0.1:8010/v1/predict
ORIGINES_WEB : les pages web autorisees a appeler l'API, separees par des virgules
(8081 Expo, 8082 Flutter web). API_URL : l'adresse utilisee par le site Django.
Apres toute modification de .env : redemarrer l'API. Verification : python verifier_cors.py

## Applications web (depuis ce dossier)
    Flask  (modele dans le site) : flask --app web_flask/app run --port 5000
    Django (appelle l'API)       : cd web_django ; python manage.py migrate
                                   python manage.py runserver 8080
    Historique Django            : http://localhost:8080/admin/ (python manage.py createsuperuser)

## Application mobile
Parcours choisi : React Native : app_mobile/
(app_fraude/ est le squelette Flutter cree avant le cours ; il n'est pas utilise.)
Adresse et cle de l'API : app_mobile/src/config.js
    React Native : cd app_mobile ; npm install ; npm run web   (port 8081, ou npx expo start + Expo Go)
Essai de la couche service sans ecran : cd app_mobile ; node --no-warnings essai.mjs
(le cas 5 a besoin du serveur muet : python muet.py, port 8998)

## Contrat
POST /v1/predict, en-tete X-API-Key
envoi    : {montant, anciennete, freq_24h, nuit}
reponse  : {fraude, probabilite, version_modele, id_requete}
Test : Mme Benali (1800, 30, 4, 1) -> probabilite 0.6738 avec models/model.pkl
(le support annonce 0.8899 : ce n'est pas la meme instance de foret, ecart deja note aux TP 8 a 10)

## Ports
8010 API   5000 Flask   8080 Django   8081 Expo web   8082 Flutter web   8998 serveur muet

## Captures
captures/capturer.py prend les captures avec le navigateur Brave du poste (Playwright) ;
les images sont dans captures/, les sorties texte de chaque etape dans sorties/.
