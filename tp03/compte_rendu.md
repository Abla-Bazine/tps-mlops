# TP 3 — Enregistrer modèles et artefacts dans MLflow

**Objectif :** journaliser une exécution complète (paramètres, métriques, tags de traçabilité, artefacts et modèle packagé avec sa signature), enregistrer trois versions dans le registre, piloter leur cycle de vie avec des alias, démontrer un retour arrière sans toucher au code, et servir le modèle promu en HTTP.

> **Note :** l'expérience `tp3-registre` de la séance n'avait pas été conservée dans `mlflow.db`. Le TP a été **rejoué le 22/12/2026**, sur le même poste, avec le même script et les mêmes commandes. Toutes les sorties ci-dessous viennent de ce rejeu.

## Ce qui a été fait

- [`src/train_complet.py`](../src/train_complet.py) journalise pour chaque exécution :
  - 2 paramètres et 4 métriques (`f1`, `precision`, `recall`, `roc_auc`) ;
  - 3 tags (`auteur`, `commit`, `jeu_de_donnees`) ;
  - 2 artefacts (`confusion.png`, `importances.json`) ;
  - le modèle, packagé avec sa signature et un exemple d'entrée.
- Trois exécutions ont été lancées : `rf-200-8` (F1 = 0,8549), `rf-300-12` (F1 = 0,8636) et `rf-500-16` (F1 = 0,8669).
- Les trois meilleures sont devenues les versions 1, 2 et 3 du modèle `fraude`.
- Alias : `staging` désigne la v2 et `production` la v1, avec la description « validée par le métier ».
- **Retour arrière :** on a déplacé `production` sur la v2 (le service sert `[1]`), puis on l'a ramené sur la v1 (le service sert encore `[1]`). Le code du client n'a pas changé entre les deux appels.
- **Service HTTP :** `mlflow models serve -m models:/fraude@production -p 8000 --env-manager local`. L'appel valide renvoie `{"predictions": [1]}` avec le code 200. L'appel invalide renvoie le code 400 avec un message qui liste les colonnes attendues.

Sorties :
- [Étape 2 : contenu du dossier `model`](sorties/etape2_contenu_modele.txt)
- [Étapes 3 à 5 : registre, alias et retour arrière](sorties/etapes3a5_registre_alias_retour_arriere.txt)
- [Étapes 6 et 7 : traces `curl` de l'appel valide et de l'appel invalide](sorties/etapes6_7_curl_valide_invalide.txt)

Captures :
- [Onglet Artifacts](captures/tp03_artefacts_execution.png)
- [Exécution : paramètres, tags et modèle enregistré](captures/tp03_execution_parametres_tags_modele.png)
- [Onglet Models : trois versions, deux alias](captures/tp03_registre_3_versions_2_alias.png)

**Deux constats en rejouant le TP :**
1. Avec MLflow 3.16, le modèle n'apparaît plus dans l'onglet Artifacts de l'exécution. Il est rangé à part comme *logged model* (`mlartifacts/5/models/m-…/artifacts`) et il est lié à l'exécution (section « Registered models » de la capture).
2. L'exemple de l'étape 5 de l'énoncé envoie `montant = 8500`, un entier. Il a été **refusé par la signature** : `Incompatible input types for column montant. Can not safely convert int64 to float64`. Le modèle a été entraîné avec un `montant` décimal (`double`) : il faut envoyer `8500.0`. C'est la signature qui fait son travail (voir la question 5).

## Réponses aux questions

**1. Trois éléments du dossier `model`, en plus du fichier sérialisé.** Voici le contenu réel : `MLmodel`, `conda.yaml`, `python_env.yaml`, `requirements.txt`, `input_example.json`, `serving_input_example.json` et `model.pkl` (13,9 Mo).
- **`MLmodel`** : la carte d'identité du modèle. Il indique les *flavors* (`python_function`, `sklearn`), c'est-à-dire comment le recharger, ainsi que la version de scikit-learn (1.9.1) et de Python (3.11.8), le `run_id` d'origine et la **signature** (nom et type de chaque colonne). Sans lui, `mlflow models serve` ne saurait pas charger le fichier.
- **`conda.yaml`, `python_env.yaml` et `requirements.txt`** : l'environnement à recréer pour servir le modèle ailleurs avec les mêmes versions de bibliothèques. Un pickle rechargé avec une autre version de scikit-learn peut échouer ou se comporter autrement.
- **`input_example.json` et `serving_input_example.json`** : un exemple d'entrée valide. Il sert de documentation, et de test de fumée après un déploiement (le corps exact à envoyer à `/invocations`).

**2. Version ou alias.** Une **version** est une copie numérotée et **immuable** d'un modèle (v1, v2, v3), rattachée à une exécution. Un **alias** est une **étiquette mobile** qui pointe vers une version, et qu'on déplace (`production` → v1). Le service charge `models:/fraude@production` : promouvoir ou revenir en arrière revient à déplacer l'alias, sans modifier le code, sans reconstruire et sans redéployer. Nous l'avons fait (v1, puis v2, puis v1) sans toucher au client. Le passage reste instantané et traçable.

**3. Expliquer une décision prise il y a six mois.**
- **La version servie ce jour-là.** MLflow ne garde pas l'historique des déplacements d'alias : il faut donc que chaque prédiction journalise la version du modèle qui a répondu. C'est ce que font nos API aux TP 10 et 11 (`version_modele` et l'identifiant de requête).
- **L'exécution d'origine** (`run_id`, dans `MLmodel`) :
  - ses **paramètres** ;
  - ses **métriques** (le niveau de qualité accepté à l'époque) ;
  - ses **artefacts** : la matrice de confusion, et les **importances** des variables pour justifier les facteurs de décision ;
  - ses **tags** : le **commit** du code et la **version des données**.
- **La signature et l'environnement** : on peut recharger exactement ce modèle et rejouer la transaction pour retrouver la même sortie.
- **La description de la version :** qui l'a validée, et quand (« validée par le métier »).

**4. Pourquoi le commit Git et la version des données en tags.** Le modèle dépend de trois choses : le code, les données et les paramètres. MLflow journalise les paramètres, mais il ne sait rien du code ni des données. Le **commit** désigne la version exacte du code (`a26e6f8` sur notre capture), et la **version des données** désigne le jeu exact. Avec les deux, on peut reconstruire le modèle, comprendre l'écart entre deux exécutions et faire un audit.

Notre rejeu montre aussi le piège inverse. Le tag `jeu_de_donnees` vaut « transactions v1 » parce qu'il est **écrit en dur** dans le script, alors que les données sont en **v2** depuis le TP 4 (MD5 `21e2037…`). Un tag faux est pire que pas de tag. Il faut le **calculer automatiquement**, par exemple en lisant l'empreinte MD5 dans `data/transactions.csv.dvc`.

**5. La signature pour l'équipe API du TP 10.** La signature est le **contrat d'entrée** du modèle : 4 colonnes obligatoires, `montant` en `double`, `anciennete`, `freq_24h` et `nuit` en `long`.
- **Elle donne le schéma à exposer :** l'équipe API n'a pas à deviner les noms et les types, et elle en dérive directement ses validations (le schéma Pydantic de FastAPI au TP 10).
- **Elle protège le service :** une requête mal formée est rejetée tout de suite avec un message clair (code 400, colonne `nuit` manquante, dans notre trace). Sans signature, l'erreur surviendrait plus loin, dans scikit-learn, avec un message incompréhensible.
- **Elle détecte les écarts de type :** elle a rejeté notre `montant = 8500` entier. L'API doit donc convertir les montants en décimaux avant d'appeler le modèle.
