| Critere              | Manuel (TP 3)         | H2O AutoML                | FLAML                |
|----------------------|-----------------------|---------------------------|----------------------|
| F1 sur le jeu test   | 0.8593                | 0.8623                    | 0.8359               |
| Modele retenu        | foret 300             | Stacked Ensemble          | LightGBM             |
| Latence mediane      | 61 ms (sans HTTP)     | 347 a 535 ms              | 31 a 33 ms           |
| Taille du modele     | 16.1 Mo               | 5.11 Mo                   | 44 Ko                |
| Dependances en prod  | Python                | Python + Java             | Python               |
|                      |                       | + serveur H2O             |                      |
| Explicabilite        | moyenne (300 arbres)  | faible (ensemble de       | bonne (un seul       |
|                      |                       | 10 modeles)               | modele)              |
