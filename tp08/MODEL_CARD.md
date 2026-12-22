# Fiche modèle — détection de fraude

## Usage prévu
Signaler une transaction pour vérification humaine et fournir une explication au client.

## Usages exclus
Blocage définitif sans revue humaine ; décision de crédit.

## Données et performances
Jeu synthétique de transactions ; le support indique 5 000 lignes et 11,4 % de fraudes. Sur le test de référence : F1 0,8636, précision 0,8769, rappel 0,8507.

## Explicabilité et équité
SHAP TreeExplainer pour les décisions et explications globales. Variables dominantes : montant, ancienneté, nuit et fréquence. Pour le groupe fictif utilisé dans le TP, les fausses alertes sont 1,08 % pour A et 2,13 % pour B ; l'ancienneté peut agir comme variable proxy.

## Limites connues
Le jeu d'exercice est synthétique et ne valide pas une utilisation réelle. Les explications décrivent le comportement du modèle, pas des causes certaines. Le groupe A/B est artificiel et ne constitue pas un audit légal. LIME est sensible à l'échantillonnage local. Les performances et seuils doivent être recalculés sur des données récentes représentatives ; toute alerte doit être revue par une personne.

## Alternatives et revue
Logistique avec log(montant) : F1 0,8593. EBM : F1 0,8538. Revue métier à planifier dans six mois.
