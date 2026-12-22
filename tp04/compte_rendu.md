# TP 4 — Versionner données et expérimentations avec DVC

**Objectif :** sortir les données de Git, versionner deux versions du jeu de données et revenir de l'une à l'autre, décrire le pipeline dans `dvc.yaml`, observer le cache et le déclenchement ciblé, comparer des expérimentations, et prouver qu'un collègue retrouve exactement les mêmes données.

## Ce qui a été fait

- **DVC :** initialisé, avec un stockage distant local `C:\dvcstore` (`.dvc/config`) ; `data/transactions.csv` est suivi par [`data/transactions.csv.dvc`](../data/transactions.csv.dvc).
- **Deux versions des données**, chacune marquée d'un tag Git :

  | Tag | Commit | Données | MD5 | Taille |
  |---|---|---|---|---|
  | `v1` | `e8aa8e5` initialisation DVC | version 1 | `cf9f6f86c141e7df32c61715c493483f` | 85 902 octets |
  | `v2` | `f64ec04` jeu de données v2 | version 2 | `21e203794a21e494f757ce4d886c6265` | 86 374 octets |
  | `v3` | `fa48861` pipeline DVC complet | version 2 | `21e203794a21e494f757ce4d886c6265` | 86 374 octets |

- **Pipeline en trois étapes** ([`dvc.yaml`](../dvc.yaml)) : `preparer`, `entrainer` et `evaluer`, avec leurs dépendances, leurs paramètres et leurs sorties. Les empreintes sont figées dans [`dvc.lock`](../dvc.lock).

> **Sorties rejouées le 22/12/2026.** Les sorties de la séance n'avaient pas été gardées. Elles ont été produites à nouveau dans un **clone du dépôt**, comme le ferait un collègue à l'étape 8. On y a récupéré les données depuis `C:\dvcstore`, puis enchaîné les étapes 6 et 7. Les F1 obtenus sont **identiques au chiffre près** à ceux de la séance, qui sont enregistrés dans l'historique Git par les commits `dvc: commit experiment`.

### Étape 6 : exécution, puis cache ([sortie complète](sorties/etape6_dvc_repro_execution_puis_cache.txt))

```
$ dvc repro          # 1er passage, rien en cache chez le collègue
Running stage 'preparer':  ... Running stage 'entrainer':  ... Running stage 'evaluer':
evaluation : {'f1': 0.8593, 'precision': 0.876, 'recall': 0.8433}
$ dvc repro          # 2e passage consécutif
Stage 'preparer' didn't change, skipping
Stage 'entrainer' didn't change, skipping
Stage 'evaluer' didn't change, skipping
Data and pipelines are up to date.
$ dvc repro          # après max_depth: 20 -> 6 dans params.yaml
Stage 'preparer' didn't change, skipping
Running stage 'entrainer':  ...  Running stage 'evaluer':
$ dvc metrics show
reports\metrics.json  f1 0.8293  precision 0.9107  recall 0.7612
```

### Étape 7 : trois expérimentations, aucun commit ([sortie complète](sorties/etape7_dvc_exp_show.txt))

| Expérimentation | n_estimators | max_depth | F1 | Précision | Rappel |
|---|---|---|---|---|---|
| `master` (référence) | 600 | 20 | 0,8593 | 0,8760 | 0,8433 |
| wedgy-jota | 300 | 8 | 0,8594 | 0,9016 | 0,8209 |
| sewed-taal | 300 | 16 | **0,8626** | 0,8828 | 0,8433 |
| other-code | 600 | 20 | 0,8593 | 0,8760 | 0,8433 |

La troisième reprend les paramètres du commit : DVC a réutilisé le résultat déjà calculé au lieu de réentraîner. `git log` est inchangé après les trois expérimentations.

### Étape 8 : clone et `dvc pull` ([sortie complète](sorties/etape8_clone_dvc_pull_md5.txt))

```
$ ls data                      ->  transactions.csv.dvc          (le CSV n'est pas dans Git)
$ dvc pull data/transactions.csv.dvc
A       data\transactions.csv
1 file fetched and 1 file added
MD5 chez le collègue   : 21e203794a21e494f757ce4d886c6265   (86 374 octets)
MD5 sur le poste       : 21e203794a21e494f757ce4d886c6265
MD5 dans le .dvc       : 21e203794a21e494f757ce4d886c6265
```

## Réponses aux questions

**1. Pourquoi `.git` ne diminue pas après la suppression du gros fichier ?** Git conserve **tout l'historique**. Le commit qui ajoutait le fichier reste dans l'historique (et dans le *reflog*), et le contenu du fichier y est stocké une fois pour toutes. `git reset` ou `git rm` déplacent un pointeur ou créent un nouveau commit, mais ils n'effacent pas l'objet. Le ramasse-miettes ne supprime que les objets devenus inaccessibles, après expiration du reflog (30 à 90 jours). Pour vraiment purger, il faut réécrire l'historique (`git filter-repo`), expirer le reflog, lancer `git gc --prune=now` et forcer le push. Les clones existants gardent malgré tout leur copie.

Notre propre dépôt en est l'exemple : `.git` pèse **532 Mo**. Les modèles MLflow de `mlartifacts/` (des fichiers de 8 à 16 Mo chacun) ont été commités dès le premier commit (« état initial du TP3 ») et y resteront. C'est pour cela que le rendu est publié dans un dépôt neuf.

**2. Le contenu du `.dvc`, et l'emplacement réel des données.** Le `.dvc` ne contient que des métadonnées :

```yaml
outs:
- md5: 21e203794a21e494f757ce4d886c6265
  size: 86374
  hash: md5
  path: transactions.csv
```

Les données elles-mêmes sont à trois endroits :
- dans le **cache local** du projet, `.dvc/cache/files/md5/21/e203794a21e494f757ce4d886c6265`, rangé par empreinte ;
- dans le **stockage distant** après `dvc push` (`C:\dvcstore`, avec la même arborescence par empreinte) ;
- dans l'espace de travail, comme copie ou lien du cache.

Le `.dvc` fait le lien entre le commit Git et le contenu exact.

**3. `git checkout v1` sans `dvc checkout`.** Nous l'avons reproduit ([sortie](sorties/question3_checkout_v1_sans_dvc.txt)) :

```
.dvc après git checkout v1 : md5 cf9f6f86...  (Git annonce la v1)
fichier réellement présent : md5 21e20379...  (c'est toujours la v2)
$ dvc status  ->  changed outs: data\transactions.csv
```

Le collègue croit travailler sur la v1, mais il entraîne et évalue en réalité sur la **v2**. Ses résultats sont attribués à la mauvaise version des données, et il ne retrouve pas les chiffres de la v1 sans comprendre pourquoi. Il peut même commiter ce mélange : le code et les paramètres de la v1 avec les données de la v2. Seul `dvc status` signale l'incohérence. Après `dvc checkout`, ou `dvc pull` si le cache ne contient pas la v1, le fichier reprend bien l'empreinte `cf9f6f86…`.

**4. Seul `max_depth` change : pourquoi `preparer` n'est-il pas rejoué ?** DVC compare les empreintes de ce que **chaque étape déclare** dans `dvc.yaml` avec celles enregistrées dans `dvc.lock`. L'étape `preparer` dépend de `src/preparer.py`, de `data/transactions.csv` et du paramètre `preparation.test_size`. `max_depth` est déclaré seulement dans `entrainer` (`entrainement.max_depth`). Les entrées de `preparer` sont inchangées, donc ses sorties en cache restent valables et elle est sautée (« didn't change, skipping »). Seules `entrainer` et `evaluer`, qui dépend de `models/model.pkl`, sont rejouées.

**Défaut repéré en écrivant cette réponse :** `preparer.py` lit aussi `preparation.random_state`, mais `dvc.yaml` ne le déclare pas. Une modification de la graine ne relancerait donc pas la préparation, et le cache servirait un découpage périmé. Il faut ajouter `preparation.random_state` aux paramètres de l'étape.

**5. DVC et MLflow se recouvrent-ils ?** Un peu : tous deux peuvent stocker des métriques, des paramètres et des fichiers. Mais leurs rôles sont complémentaires.
- **DVC** répond à la question « qu'est-ce qui a produit quoi ? », **avec Git**. Il versionne les données et les modèles volumineux à côté du code, décrit le pipeline sous forme de graphe, ne rejoue que les étapes touchées (cache), et permet de revenir à n'importe quel couple code + données d'un commit (`git checkout` + `dvc checkout`). Ses expérimentations sont des références Git.
- **MLflow** répond aux questions « quel essai est le meilleur, et lequel sert en production ? ». Il apporte le **suivi** des exécutions avec une interface de comparaison, le **registre** avec ses versions et ses alias, le **packaging** du modèle (signature et environnement) et le **service** HTTP.

On utilise donc DVC pour la **reproductibilité** des données et du pipeline, et MLflow pour l'**expérimentation** et le **déploiement**. On les relie en journalisant dans MLflow le commit Git et l'empreinte DVC des données (TP 3, question 4).
