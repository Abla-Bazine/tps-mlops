# TP 7 — Résultats obtenus sur ce poste (25/11/2026)

Services lancés depuis la racine du dépôt : Prefect 3.9.2 (`prefect server start`, http://127.0.0.1:4200), MLflow 3.16.1 (port 5000), worker `pool-tp`, Node-RED 5.0.9 (http://127.0.0.1:1880), modèle `models:/fraude-flaml@production` servi sur le port 8101.

## Prefect (étapes 2 à 5)

| Étape | Exécution | Résultat |
|---|---|---|
| 2 — workflow | `amusing-lemming` | `dvc repro` à jour ; `F1 0.8636 >= 0.82 : modele accepte` ; `NOTIFICATION equipe : nouveau modele F1=0.8636` ; **Completed** |
| 3 — règle de qualité (`max_depth: 2`) | `persimmon-sloth` | `ValueError: F1 0.2013 < seuil 0.82 : modele refuse` ; **Failed** ; aucune notification |
| 3 — retour à `max_depth: 12` | `pompous-woodlouse` | `Stage 'entrainer' is cached - skipping run` ; F1 0,8636 ; **Completed** |
| 4 — planification | déploiement `reentrainement-fraude/hebdomadaire` | id `8086cece-d985-4da5-ba13-3c71d36eccb2`, cron `0 6 * * 1`, pool `pool-tp`, worker démarré |

Le workflow livré inclut aussi la tâche `controler_explicabilite` demandée au TP 8 (étape 14), entre la validation et la notification : `montant 0.586, freq_24h 0.283, anciennete 0.264, nuit 0.194` → `montant en tete (44%)`.

## Node-RED (étapes 6 à 9)

Flux 1 « Réentraîner d'un clic » (onglet construit le 24/11, conservé) — clic sur le bouton :

```
[Réponse de Prefect] Exécution emerald-malkoha créée, état : Scheduled
worker : Task run 'notifier-562' - NOTIFICATION equipe : nouveau modele F1=0.8636
worker : Flow run 'emerald-malkoha' - Finished in state Completed()
```

Flux 2 « Surveiller le modèle » — service en marche, toutes les 10 s :

```
2026-11-25T13:03:38.743Z [Alerte fraude] Transaction suspecte : 8500 MAD la nuit
2026-11-25T13:03:48.737Z [Alerte fraude] Transaction suspecte : 8500 MAD la nuit
```

Service du modèle arrêté (panne simulée) — barre Debug et `alertes.log` :

```
2026-11-25T13:04:08.723Z ALERTE service du modele indisponible : RequestError: connect ECONNREFUSED 127.0.0.1:8101
2026-11-25T13:04:18.723Z ALERTE service du modele indisponible : RequestError: connect ECONNREFUSED 127.0.0.1:8101
2026-11-25T13:04:28.727Z ALERTE service du modele indisponible : RequestError: connect ECONNREFUSED 127.0.0.1:8101
2026-11-25T13:04:38.739Z ALERTE service du modele indisponible : RequestError: connect ECONNREFUSED 127.0.0.1:8101
```

Aucun message « Transaction normale » pendant la panne (règle 2 du switch `== 0`, pas `otherwise`). Après relance du service, les alertes de panne cessent et « Transaction suspecte » réapparaît.

`flows.json` est l'export des deux onglets tels que déployés dans Node-RED ; `alertes.log` est le journal produit pendant la panne.

## Reste à faire à la main

Les captures d'écran demandées (tableau de bord Prefect avec une exécution verte et une rouge, onglet Deployments, flux 1 après un clic, flux 2 avant et pendant la panne) se prennent dans le navigateur. Les exécutions ci-dessus figurent dans l'interface Prefect tant que le serveur garde sa base.
