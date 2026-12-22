# TP 10 - Bilan

## Mesures (etapes 6 et 7)
| Mesure                          | req/s | mediane    | p95        |
|---------------------------------|-------|------------|------------|
| Modele charge une seule fois    | 7     | 124.9 ms   | 253.9 ms   |
| Modele recharge a chaque appel  | 2     | 481.6 ms   | 720.2 ms   |
| 1 processus, 20 clients         | 8     | 2478.9 ms  | 4040.1 ms  |
| 2 processus, 20 clients         | 17    | 985.6 ms   | 2517.5 ms  |

Rapport etape 6 : 481.6 / 124.9 = 3.9 fois plus lent quand le modele est recharge.
Rapport etape 7 : 17 / 8 = 2.1 fois plus de debit avec 2 processus.
Valeurs absolues plus elevees que dans le support (machine plus lente) ; les rapports sont les memes.

## Securite (etapes 9 a 16)
| Pratique             | Attaque            | Brouillon                                  | Version securisee                              |
|----------------------|--------------------|--------------------------------------------|------------------------------------------------|
| 1 HTTPS              | espion             | cle "admin" et dossier lus en clair        | octets chiffres (16 03 01 ...), rien de lisible |
| 2 Cle d'API          | dictionnaire       | cle trouvee en 11 essais ('admin')         | 14 essais, 14 x 401, cle non trouvee           |
| 3 Secrets            | docker history     | k3y-ex3mple-2026 visible (history+printenv)| aucune ligne, printenv vide, pas de .env       |
| 4 Validation         | entrees piegees    | 3 x 200 absurdes (dont nuit=7), 3 x 500    | 6 x 422, modele jamais appele                  |
| 5 Limite de debit    | 100 requetes       | 100 x 200                                  | 53 x 200 puis 47 x 429                         |
| 6 Erreurs discretes  | montant = abc      | 500, 4822 caracteres de trace (chemin, libs)| 422, 151 caracteres ; brouillon corrige : 21  |
| 7 Sans privileges    | touch dans models/ | root : modele_pirate.pkl cree              | app : Permission denied                        |
| 8 Journal            | lecture des logs   | 110 lignes "cle=admin donnees=..."         | 0 ligne avec la cle ; 14x401, 7x422, 49x429    |

## Ecarts avec le support
- Probabilite de Mme Benali : 0.6738 au lieu de 0.8899 (models/model.pkl n'est pas la meme
  instance de foret ; meme ecart deja note aux TP 8 et 9). Valeur identique partout :
  Flask, FastAPI, API v1, version securisee, conteneur Docker.
- Port 8010 au lieu de 8000 pour les etapes 2 a 7 : le port 8000 est occupe par un autre
  conteneur (Airbyte) sur cette machine.
- Mesures et attaques lancees sur 127.0.0.1 au lieu de localhost : sous Windows, Python essaie
  d'abord ::1 (IPv6) et perd environ 2 s par connexion, ce qui faussait les mesures.
