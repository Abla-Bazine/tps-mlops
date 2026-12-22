# TP 7 — Mise en route locale

Depuis la racine du dépôt, avec Prefect installé :

1. `prefect server start` et ouvrir `http://127.0.0.1:4200`.
2. Dans un second terminal, `prefect config set PREFECT_API_URL=http://127.0.0.1:4200/api`.
3. Lancer `python tp07/flow_mlops.py`.
4. Créer le pool : `prefect work-pool create --type process pool-tp`.
5. Déployer depuis la racine : `prefect --no-prompt deploy tp07/flow_mlops.py:reentrainement --name hebdomadaire --pool pool-tp --cron '0 6 * * 1'`.
6. Démarrer le worker : `prefect worker start --pool pool-tp`.

Copier l'ID du déploiement dans `flows.json` à la place de `PREFECT_DEPLOYMENT_ID`, puis importer le JSON dans Node-RED. Le fichier d'alertes est redirigé vers `tp07/alertes.log` pour ne rien écrire hors du dossier demandé. Le workflow appelle `dvc repro` et lit les métriques de la racine du dépôt : son exécution modifiera les sorties du pipeline à la racine. Lancer cette étape uniquement quand ces sorties peuvent être régénérées.
