# TP 11 - Bilan
Parcours mobile : React Native     Appareil : navigateur (Brave, http://localhost:8081)

## Contrat (etape 3)
| Champ envoye | Type    | Bornes              |   | Champ renvoye  | Type    |
|--------------|---------|---------------------|---|----------------|---------|
| montant      | float   | > 0 et <= 1 000 000 |   | fraude         | bool    |
| anciennete   | int     | 0 a 600 (mois)      |   | probabilite    | float   |
| freq_24h     | int     | 0 a 500             |   | version_modele | str     |
| nuit         | int     | 0 ou 1              |   | id_requete     | str     |

Champ inconnu refuse (extra="forbid"). Cle dans l'en-tete X-API-Key.
Codes : 200 prediction ; 401 cle absente ou invalide ; 422 donnees hors contrat ;
429 plus de 60 requetes par minute pour une cle.
Adresse : http://localhost:8010 sur le poste ; http://10.22.58.111:8010 depuis le wifi
(verifie : /health -> 200) ; http://10.0.2.2:8010 depuis un emulateur Android.

## Flask et Django (etapes 4 a 9)
| Test                      | Flask v1                              | Flask v2                       | Django                                                        |
|---------------------------|---------------------------------------|--------------------------------|---------------------------------------------------------------|
| Mme Benali                | Fraude probable : 0.6738              | Fraude probable : 0.6738       | Fraude probable : 0,6738 - modele 1.0.0, reference 84e4285f   |
| montant = -5              | Transaction normale : 0.0011 (absurde)| Valeur hors bornes : montant   | Assurez-vous que cette valeur est superieure ou egale a 0.01. |
| API arretee               | (sans objet)                          | (sans objet)                   | Service de prediction indisponible, reessayez plus tard.      |

Autres dossiers Django : (250, 84, 1, jour) -> normale 0,0 (9c7d909e) ;
(12000, 2, 15, nuit) -> fraude 1,0 (489d95d9). Les trois references sont dans le
journal de l'API et dans l'administration ; le test -5 n'apparait dans aucun des deux.

## Plan de tests (etape 17)
| # | Test                  | Message attendu                         | Obtenu                                                                     | Capture |
|---|-----------------------|-----------------------------------------|----------------------------------------------------------------------------|---------|
| 1 | Mme Benali            | verdict, 0.8899, version, reference     | Fraude probable, 0.6738, modele 1.0.0, ref. dccc8197                       | captures/plan_mobile_test1.png |
| 2 | montant = -5          | Donnees saisies invalides.              | Donnees saisies invalides.                                                 | captures/mobile_4_erreur.png |
| 3 | mauvaise cle          | Application non autorisee.              | Application non autorisee. (console : 401)                                 | captures/plan_mobile_test3.png |
| 4 | conteneur arrete      | Pas de connexion / Service indisponible | appli : Pas de connexion au service. ; Django : Service de prediction indisponible | captures/plan_mobile_test4.png, captures/django_3_api_arretee.png |
| 5 | API muette            | Le service ne repond pas, reessayez.    | Le service ne repond pas, reessayez. (bouton grise environ 8 s)            | captures/plan_mobile_test5.png, captures/mobile_2_chargement.png |
| 6 | sans CORS (web)       | Pas de connexion au service.            | Pas de connexion au service. ; console : blocked by CORS policy ; journal : OPTIONS 400 | captures/plan_mobile_test6.png |
| 7 | Django, montant -5    | refuse, aucune ligne dans le journal    | refuse par le formulaire ; journal : 6 lignes avant, 6 apres              | captures/django_2_moins5.png |
| 8 | mode avion (tel.)     | Pas de connexion au service.            | non joue : pas de telephone (parcours joue dans le navigateur)            | - |

## Trace (etape 16)
Reference application : dccc8197    Reference Django : cd1107cc
Lignes du journal (docker logs fraude-tp11) :
    INFO: 172.17.0.1:57042 - "OPTIONS /v1/predict HTTP/1.1" 200 OK
    2026-12-11 09:00:24,966 INFO prediction id=dccc8197 version=1.0.0 proba=0.6738 duree_ms=799.7
    2026-12-11 09:00:31,704 INFO prediction id=cd1107cc version=1.0.0 proba=0.6738 duree_ms=106.5
La ligne OPTIONS (pre-verification CORS) n'existe que pour l'application web, pas pour Django.

## Ecarts avec le support
- Probabilite de Mme Benali : 0.6738 au lieu de 0.8899 (meme modele qu'aux TP 8 a 10).
- Port de l'API : 8010 au lieu de 8000 (8000 occupe par le conteneur Airbyte).
- Django 5.2.20 au lieu de 6.1.3 : Django 6 demande Python 3.12, le .venv est en Python 3.11.
- Les appels Python visent 127.0.0.1 : sous Windows, localhost fait perdre environ 2 s par connexion.
