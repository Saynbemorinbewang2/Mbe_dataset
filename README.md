# Sécurité alimentaire et exploitation minière artisanale — Mbé (Adamaoua, Cameroun)

Jeu de données d'enquête auprès de **485 ménages** dans quatre villages de l'arrondissement de Mbé (département de la Vina, région de l'Adamaoua, Cameroun), collecté en 2026. L'enquête compare la sécurité alimentaire des ménages entre **villages miniers** et **villages non-miniers**, dans un contexte d'essor de l'exploitation minière artisanale de l'or.

> **Statut :** première version (données + documentation). Dépôt public, en accès ouvert.

---

## 📋 Contenu du dépôt

```
.
├── data/
│   ├── dataset_anonymise.csv          # Données complètes anonymisées (485 lignes)
│   ├── indicateurs_menages.csv        # Indicateurs calculés par ménage
│   └── Dataset_anonymise_MSAN_Mbe_2026.xlsx  # Même contenu + dictionnaire (Excel)
├── scripts/
│   ├── audit.py                       # Audit de la qualité des données
│   ├── build_analysis.py              # Construction du jeu d'analyse + indicateurs
│   ├── descriptive2.py                # Statistiques descriptives
│   ├── models.py                      # Modèles statistiques
│   └── robustness.py                  # Tests de robustesse
├── figures/                           # Figures descriptives (PNG)
├── DICTIONNAIRE.md                    # Dictionnaire des variables
├── CITATION.cff                       # Métadonnées de citation
├── LICENSE                            # Licence CC BY 4.0
└── README.md                          # Ce fichier
```

## 🗺️ Villages enquêtés

| Village | Statut | Ménages |
|---|---|---|
| Ngaouyanga | Minier | — |
| Nguessek-Tat | Minier | — |
| Sassa Mbersi | Non-minier | — |
| Wack | Non-minier | — |
| **Total** | | **485** (256 miniers, 229 non-miniers) |

## 📊 Indicateurs fournis

- **SCA** — Score de Consommation Alimentaire (0–112 ; classes pauvre / limite / acceptable)
- **SDA-8** — Score de diversité alimentaire sur 24 h, 8 groupes (0–8)
- **rCSI** — Indice réduit des stratégies d'adaptation
- **LCS** — Stratégies d'adaptation basées sur les moyens d'existence (aucune / stress / crise / urgence)

> **Note sur le SDA-8 :** il s'inspire du HDDS (FAO) sans en reprendre les 12 groupes ; le questionnaire ne couvre pas, en rappel de 24 h, les groupes viande, œufs et légumineuses. C'est un indicateur de diversité valide, à interpréter comme tel.

## 🔒 Anonymisation

Ce jeu de données a été **dépersonnalisé** avant diffusion. Ont été supprimés : les noms (répondants et enquêteurs), les coordonnées GPS, les identifiants techniques (UUID) et les champs de texte libre identifiants. Chaque ménage porte un code anonyme (`MEN_001`…). La plus petite unité géographique diffusée est le village. **Les données brutes identifiantes ne sont pas diffusées.**

## ♻️ Reproduire l'analyse

```bash
# Dépendances : Python 3, pandas, numpy, scipy, statsmodels, openpyxl
pip install pandas numpy scipy statsmodels openpyxl

# Les scripts lisent/écrivent dans un dossier out/
python scripts/build_analysis.py
python scripts/descriptive2.py
python scripts/models.py
python scripts/robustness.py
```

## 📝 Comment citer

Voir `CITATION.cff`. Citation suggérée :

> DJEDOU MISSA, D. & SAYNBE, M. R. (2026). *Sécurité alimentaire et exploitation minière artisanale, arrondissement de Mbé, Cameroun* [Jeu de données]. GitHub. [DOI à compléter]

## 🔗 Obtenir un DOI citable (Zenodo)

GitHub héberge et partage le dépôt, mais ne délivre pas de DOI. Pour rendre le jeu de données **durablement citable** :

1. Créez un compte sur [zenodo.org](https://zenodo.org) et connectez-le à votre compte GitHub.
2. Dans Zenodo, activez ce dépôt (bascule « On »).
3. Sur GitHub, créez une *release* (ex. `v1.0`).
4. Zenodo génère automatiquement un **DOI** pour cette version ; reportez-le dans ce README et dans `CITATION.cff`.

## 📄 Licence

Données et documentation sous **[Creative Commons Attribution 4.0 (CC BY 4.0)](LICENSE)**. Toute réutilisation doit créditer les auteurs.

## ✉️ Contact

DJEDOU MISSA Diane — *[adresse e-mail à compléter]*
SAYNBE Mo Ringbe (doctorant) — *[adresse e-mail à compléter]*
Sous la direction du Pr Sanoussi ATTA.
