#!/usr/bin/env python3
"""Tests de robustesse : wild cluster bootstrap, VIF, spécifications alternatives."""
import pandas as pd, numpy as np, json
from pathlib import Path
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor
import warnings
warnings.filterwarnings("ignore")
rng=np.random.default_rng(42)

OUT=Path("/home/claude/out")
df=pd.read_csv(OUT/"analysis.csv").copy()
df["taille_c"]=df["taille"]-df["taille"].mean()
df["age_c"]=df["age_cm_num"]-df["age_cm_num"].mean()
df=df.dropna(subset=["SCA","HDDS","rCSI","taille_c","cm_homme","cm_alpha","age_c"]).copy()
df["village_code"]=df["village"].astype("category")
COVARS="minier + taille_c + cm_homme + cm_alpha + age_c"
rob={}

# ---------- 1. Wild cluster bootstrap (Rademacher) pour le coef 'minier' ----------
# Méthode : impose H0 (coef minier=0), rééchantillonne les résidus par cluster avec
# poids Rademacher ±1, recalcule la stat t. p = part des |t*| >= |t_obs|.
def wild_cluster_boot(formula, data, group, param="minier", B=1999, family=None):
    # modèle non contraint (pour t observé, SE cluster)
    if family is None:
        full=smf.ols(formula,data=data).fit(cov_type="cluster",cov_kwds={"groups":data[group]})
    else:
        full=smf.glm(formula,data=data,family=family).fit(cov_type="cluster",cov_kwds={"groups":data[group]})
    t_obs=full.params[param]/full.bse[param]
    # modèle contraint (sans 'minier')
    f_restr=formula.replace(f"{param} + ","").replace(f" + {param}","").replace(f"~ {param}","~ 1")
    if family is None:
        restr=smf.ols(f_restr,data=data).fit()
        resid=restr.resid.values
        fitted=restr.fittedvalues.values
    else:
        restr=smf.glm(f_restr,data=data,family=family).fit()
        resid=(data[formula.split("~")[0].strip()].values - restr.fittedvalues.values)
        fitted=restr.fittedvalues.values
    groups=data[group].values
    uniq=pd.unique(groups)
    yname=formula.split("~")[0].strip()
    count=0
    for _ in range(B):
        w={g:rng.choice([-1.0,1.0]) for g in uniq}
        wv=np.array([w[g] for g in groups])
        ystar=fitted + resid*wv
        d2=data.copy(); d2[yname]=ystar
        try:
            if family is None:
                fm=smf.ols(formula,data=d2).fit(cov_type="cluster",cov_kwds={"groups":d2[group]})
            else:
                fm=smf.glm(formula,data=d2,family=family).fit(cov_type="cluster",cov_kwds={"groups":d2[group]})
            tstar=fm.params[param]/fm.bse[param]
            if abs(tstar)>=abs(t_obs): count+=1
        except Exception:
            continue
    p=(count+1)/(B+1)
    return round(float(t_obs),3), round(float(p),4)

# NB: avec 4 clusters, seulement 2^4=16 combinaisons de signes distinctes -> p discret.
print("Wild cluster bootstrap (Rademacher, B=1999) — p du coefficient 'minier':")
for name,(f,fam) in {
    "M1 SCA (OLS)":(f"SCA ~ {COVARS}",None),
    "M2 HDDS (OLS)":(f"HDDS ~ {COVARS}",None),
    "M3 rCSI (NB)":(f"rCSI ~ {COVARS}",sm.families.NegativeBinomial(alpha=1.0)),
}.items():
    t,p=wild_cluster_boot(f,df,"village_code",B=1999,family=fam)
    rob[name]={"t_obs":t,"p_wildboot":p}
    print(f"  {name:16} t={t:+.2f}  p={p:.4f}")

# ---------- 2. VIF (multicolinéarité) ----------
Xv=df[["minier","taille_c","cm_homme","cm_alpha","age_c"]].assign(const=1.0)
vif={col:round(float(variance_inflation_factor(Xv.values,i)),2)
     for i,col in enumerate(Xv.columns) if col!="const"}
rob["VIF"]=vif
print("\nVIF (multicolinéarité, <5 = OK):", vif)

# ---------- 3. Spécification alternative : sans covariables ----------
print("\nSpécifications alternatives (coef minier, p clustered):")
specs={}
for name,cov in {"brut (sans covariables)":"minier",
                 "avec covariables":COVARS}.items():
    m=smf.ols(f"HDDS ~ {cov}",data=df).fit(cov_type="cluster",cov_kwds={"groups":df["village_code"]})
    specs[f"HDDS_{name}"]={"coef":round(float(m.params['minier']),3),"p":round(float(m.pvalues['minier']),4)}
    print(f"  HDDS {name:26}: coef={m.params['minier']:+.3f} p={m.pvalues['minier']:.4f}")
rob["specs_HDDS"]=specs

# ---------- 4. Robustesse exclusion d'un village (leave-one-village-out) ----------
print("\nLeave-one-village-out (coef minier sur HDDS, OLS naïf) :")
loo={}
for v in df["village"].unique():
    sub=df[df["village"]!=v]
    if sub["minier"].nunique()<2:
        loo[v]="exclu annule le contraste"; print(f"  sans {v:14}: (contraste minier/non-minier rompu)"); continue
    m=smf.ols(f"HDDS ~ {COVARS}",data=sub).fit()
    loo[v]={"coef":round(float(m.params['minier']),3),"p":round(float(m.pvalues['minier']),4)}
    print(f"  sans {v:14}: coef={m.params['minier']:+.3f} p={m.pvalues['minier']:.4f}")
rob["leave_one_village_out_HDDS"]=loo

json.dump(rob, open(OUT/"robustness.json","w",encoding="utf-8"),ensure_ascii=False,indent=2,default=float)
print("\nOK robustness")
