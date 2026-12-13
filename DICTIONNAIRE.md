# Dictionnaire des variables

## Fichier `indicateurs_menages.csv`

| Variable | Description | Type / Modalités |
|---|---|---|
| `ID_menage` | Identifiant anonyme du ménage | Texte (MEN_001…) |
| `Village` | Nom du village | Ngaouyanga, Nguessek Tat, Sassa Mbersi, Wack |
| `Statut_village` | Appartenance minière | Minier / Non-minier |
| `SCA` | Score de Consommation Alimentaire | Numérique (0–112) |
| `SCA_classe` | Classe du SCA (seuils WFP 21/35) | Pauvre / Limite / Acceptable |
| `HDDS` | Score de diversité sur 24 h (nommé **SDA-8** dans la documentation) | Entier (0–8) |
| `rCSI` | Indice réduit des stratégies d'adaptation | Numérique (≥ 0) |
| `LCS` | Stratégies d'adaptation (moyens d'existence) | Aucune / Stress / Crise / Urgence |
| `taille_menage` | Nombre de personnes dans le ménage | Entier |
| `sexe_cm` | Sexe du chef de ménage | Masculin / Féminin |
| `instruction_cm` | Niveau d'instruction du chef de ménage | Catégoriel |
| `repas_jour` | Nombre de repas par jour | Entier |

> **Attention :** dans les fichiers de données, la colonne de diversité porte le nom technique `HDDS` pour des raisons historiques. Il s'agit en réalité du **SDA-8** (8 groupes sur 24 h), et non du HDDS-12 standard de la FAO (voir README).

## Fichier `dataset_anonymise.csv`

Ce fichier contient les **261 colonnes** anonymisées du questionnaire complet (485 ménages), suivies des indicateurs calculés (`SCA`, `SCA_classe`, `HDDS`/SDA-8, `rCSI`, `LCS`). Les deux premières colonnes sont `ID_menage` et `Statut_village`, suivies du nom du village puis des réponses au questionnaire, section par section :

1. Identification et localisation (village)
2. Caractéristiques socio-démographiques du ménage
3. Activités et sources de revenu
4. Agriculture (cultures, superficies)
5. Élevage (cheptel par espèce)
6. Accès aux aliments et aux marchés
7. Section minière (villages miniers uniquement — valeurs manquantes attendues ailleurs)
8. Consommation et diversité alimentaires (fréquences 7 jours + rappel 24 h)
9. Stratégies d'adaptation basées sur les moyens d'existence
10. Stratégies d'adaptation alimentaires (rCSI) et nombre de repas

Les intitulés complets des colonnes figurent dans la première ligne du fichier CSV et dans la feuille « Dictionnaire » du fichier Excel.

## Notes de traitement

- Les fréquences de consommation sont bornées à 0–7 jours (5 valeurs aberrantes ramenées à 7).
- Une taille de ménage nulle a été reconstruite à partir de la ventilation par âge et sexe.
- Les colonnes propres à la section minière ne sont renseignées que pour les villages miniers (skip pattern attendu).
