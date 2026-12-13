#!/usr/bin/env python3
"""Les quatre modèles statistiques, avec erreurs-types naïves et clustered (village)."""
import pandas as pd, numpy as np, json
from pathlib import Path
import statsmodels.api as sm
import statsmodels.formula.api as smf
import warnings
warnings.filterwarnings("ignore")

OUT=Path("/home/claude/out")
df=pd.read_csv(OUT/"analysis.csv").copy()

# Prépare covariables (centrées/standardisées pour interprétation)
df["taille_c"]=df["taille"]-df["taille"].mean()
df["age_c"]=(df["age_cm_num"]-df["age_cm_num"].mean())
df=df.dropna(subset=["SCA","HDDS","rCSI","taille_c","cm_homme","cm_alpha","age_c"]).copy()
df["village_code"]=df["village"].astype("category")

COVARS="minier + taille_c + cm_homme + cm_alpha + age_c"

results={}

def extract(model, name, keys=("minier",)):
    out={}
    for k in model.params.index:
        out[k]=dict(coef=round(float(model.params[k]),4),
                    se=round(float(model.bse[k]),4),
                    p=float(model.pvalues[k]),
                    ci=[round(float(model.conf_int().loc[k,0]),4),
                        round(float(model.conf_int().loc[k,1]),4)])
    return out

# ---------- Modèle 1 : OLS SCA ----------
m1=smf.ols(f"SCA ~ {COVARS}", data=df).fit()
m1c=smf.ols(f"SCA ~ {COVARS}", data=df).fit(cov_type="cluster",
        cov_kwds={"groups":df["village_code"]})
results["M1_SCA_OLS"]={"naive":extract(m1,"m1"),"cluster":extract(m1c,"m1c"),
                       "r2":round(m1.rsquared,3),"n":int(m1.nobs)}

# ---------- Modèle 2 : OLS HDDS ----------
m2=smf.ols(f"HDDS ~ {COVARS}", data=df).fit()
m2c=smf.ols(f"HDDS ~ {COVARS}", data=df).fit(cov_type="cluster",
        cov_kwds={"groups":df["village_code"]})
results["M2_HDDS_OLS"]={"naive":extract(m2,"m2"),"cluster":extract(m2c,"m2c"),
                        "r2":round(m2.rsquared,3),"n":int(m2.nobs)}

# ---------- Modèle 3 : rCSI — Negative Binomial (surdispersion) ----------
# test surdispersion via Poisson d'abord
mp=smf.glm(f"rCSI ~ {COVARS}", data=df, family=sm.families.Poisson()).fit()
pearson_chi2=mp.pearson_chi2; dof=mp.df_resid
disp=pearson_chi2/dof
# Negative binomial
m3=smf.glm(f"rCSI ~ {COVARS}", data=df,
           family=sm.families.NegativeBinomial(alpha=1.0)).fit()
m3c=smf.glm(f"rCSI ~ {COVARS}", data=df,
           family=sm.families.NegativeBinomial(alpha=1.0)).fit(cov_type="cluster",
           cov_kwds={"groups":df["village_code"]})
results["M3_rCSI_NB"]={"naive":extract(m3,"m3"),"cluster":extract(m3c,"m3c"),
                       "dispersion_poisson":round(float(disp),2),
                       "irr_minier":round(float(np.exp(m3.params["minier"])),3),
                       "n":int(m3.nobs)}

# ---------- Modèle 4 : Régression ordinale sur classes SCA ----------
from statsmodels.miscmodels.ordinal_model import OrderedModel
dfo=df.dropna(subset=["SCA_classe"]).copy()
cat=pd.Categorical(dfo["SCA_classe"], categories=["Pauvre","Limite","Acceptable"], ordered=True)
dfo["y_ord"]=cat.codes
X=dfo[["minier","taille_c","cm_homme","cm_alpha","age_c"]]
m4=OrderedModel(dfo["y_ord"], X, distr="logit").fit(method="bfgs", disp=False)
# extract (ordinal: params include thresholds)
m4_out={}
for k in m4.params.index:
    m4_out[k]=dict(coef=round(float(m4.params[k]),4),
                   se=round(float(m4.bse[k]),4),
                   p=float(m4.pvalues[k]))
results["M4_SCA_ordinal"]={"params":m4_out,
                           "or_minier":round(float(np.exp(m4.params["minier"])),3),
                           "n":int(m4.nobs)}

# ---------- Résumé lisible ----------
print("="*72)
print("RÉSULTATS DES QUATRE MODÈLES — coefficient de 'minier' (= village minier)")
print("="*72)
def line(name, mnaive, mcluster, extra=""):
    b=mnaive["minier"]["coef"]; pn=mnaive["minier"]["p"]
    pc=mcluster["minier"]["p"]; sec=mcluster["minier"]["se"]
    print(f"\n{name}")
    print(f"  coef(minier) = {b:+.3f}")
    print(f"  p naïf       = {pn:.4f}")
    print(f"  p clustered  = {pc:.4f}  (SE cluster={sec:.3f})  <-- inférence honnête")
    if extra: print(f"  {extra}")

line("M1. SCA (OLS)", results["M1_SCA_OLS"]["naive"], results["M1_SCA_OLS"]["cluster"],
     f"R²={results['M1_SCA_OLS']['r2']}")
line("M2. HDDS (OLS)", results["M2_HDDS_OLS"]["naive"], results["M2_HDDS_OLS"]["cluster"],
     f"R²={results['M2_HDDS_OLS']['r2']}")
line("M3. rCSI (binomiale négative)", results["M3_rCSI_NB"]["naive"], results["M3_rCSI_NB"]["cluster"],
     f"IRR={results['M3_rCSI_NB']['irr_minier']} (surdispersion Poisson={results['M3_rCSI_NB']['dispersion_poisson']})")
print(f"\nM4. Classe SCA (ordinal logit)")
print(f"  coef(minier) = {m4_out['minier']['coef']:+.3f}  p={m4_out['minier']['p']:.4f}")
print(f"  OR(minier)   = {results['M4_SCA_ordinal']['or_minier']}  (OR<1 = plus de risque d'être en classe basse)")

print("\n>>> AVERTISSEMENT : 4 villages = 4 clusters. L'inférence clustered est")
print(">>> indicative ; voir wild cluster bootstrap (robustesse).")

json.dump(results, open(OUT/"models.json","w",encoding="utf-8"),
          ensure_ascii=False, indent=2, default=float)
print("\nOK models")
