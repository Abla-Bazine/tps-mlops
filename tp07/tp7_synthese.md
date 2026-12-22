# TP 7 — Synthèse

## Comparaison des outils

| Outil | Déclenchement | Qui le modifie ? | Échec | Versionnement | Usage adapté |
|---|---|---|---|---|---|
| Prefect | Horaire, API ou lancement manuel | Développeurs Python / MLOps | États, journaux, reprises configurées et blocage explicite aux contrôles | Code Python et configuration de déploiement | Orchestrer des traitements reproductibles et récurrents |
| Node-RED | Bouton, minuterie, événement ou erreur | Équipe technique et profils à l'aise avec les flux visuels | Nœuds Catch, branches et écriture d'incident | Export JSON des flows, à committer avec le code | Connecter rapidement services, alertes et événements |
| CI (GitHub Actions / GitLab CI) | Push, pull request, tag ou horaire | Contributeurs du dépôt | Étapes de build/test en échec, logs et statut du pipeline | Fichier YAML dans le dépôt | Vérifier et livrer le code à chaque changement |

Ces rôles se complètent : Prefect exécute les traitements, Node-RED relie des événements aux services, et la CI contrôle le code qui les décrit.

## Réponses

1. Prefect pilote des tâches de traitement et leur état ; Node-RED assemble visuellement des événements et des actions ; une CI valide automatiquement les changements de code.
2. Prefect conserve une exécution en échec et ses journaux dans l'interface. L'équipe doit retrouver l'étape fautive, son exception, les paramètres et la dernière version du code/modèle. Node-RED peut surveiller l'API Prefect et consigner ou transmettre une alerte, avec une voie de secours indépendante du service surveillé.
3. Une panne transitoire de `dvc repro` peut justifier des reprises. Une validation déterministe qui échoue doit arrêter immédiatement le workflow : la répéter ne corrigerait pas un F1 insuffisant.
4. Un bouton ouvert à tous peut consommer des ressources, déclencher des entraînements concurrents ou promouvoir indirectement un mauvais artefact. Ajouter authentification, autorisation, limitation de débit, journal d'audit, verrou de concurrence et validation avant promotion.
5. `otherwise` a capturé aussi le message d'erreur émis par le nœud HTTP et l'a affiché comme transaction normale. Il faut distinguer explicitement les valeurs valides et traiter les erreurs sur une branche dédiée ; une sonde de surveillance doit tester la panne elle-même.
6. L'interface visuelle facilite la compréhension et l'édition, mais les changements manuels sont difficiles à relire et à fusionner. L'export JSON rend le flux diffable et versionnable sans fournir à lui seul revue, tests, secrets, reproductibilité des versions de nœuds ou déploiement contrôlé.
7. Un changement de données peut déclencher un réentraînement : détecter une dérive via un job planifié ou un événement de stockage, calculer des statistiques, puis déclencher Prefect seulement après validation du signal.

Le flux Node-RED exporté doit être enregistré depuis l'instance locale : l'identifiant de déploiement Prefect et l'URL de l'instance ne peuvent pas être devinés à l'avance.
