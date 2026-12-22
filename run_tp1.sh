#!/usr/bin/env bash
# TP 1 : rejoue tout le TP (donnees + cinq entrainements journalises dans MLflow).
# Prerequis : environnement Python active et serveur MLflow lance :
#   mlflow server --backend-store-uri sqlite:///mlflow.db --port 5000
# Attention : donnees.py regenere la version 1 des donnees (graine 7).
# Depuis le TP 4, data/transactions.csv est en version 2 et suivi par DVC :
# faites "dvc checkout" apres ce script pour revenir a la version 2.
set -euo pipefail
cd "$(dirname "$0")"

python donnees.py
for p in "100 4" "200 8" "300 12" "500 16" "600 24"; do
  set -- $p
  python src/train.py "$1" "$2"
done
echo "TP1 termine - consultez http://127.0.0.1:5000"
