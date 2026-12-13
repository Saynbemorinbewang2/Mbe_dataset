#!/usr/bin/env python3
"""Analyse descriptive approfondie : Table 1 scientifique, distributions, corrélations."""
import pandas as pd, numpy as np, json
from pathlib import Path
from scipy import stats

OUT=Path("/home/claude/out")
df=pd.read_csv(OUT/"analysis.csv")
mi=df[df.minier==1]; nm=df[df.minier==0]

def mw(a,b):
    a=a.dropna(); b=b.dropna()
    u,p=stats.mannwhitneyu(a,b,alternative="two-sided")
    return p
def chi2(col):
    ct=pd.crosstab(df["statut"],df[col])
    c,p,dof,_=stats.chi2_contingency(ct)
    return p,c,dof

# ---------- TABLE 1 (format scientifique) ----------
rows=[]
def add_num(label,col,dec=1):
    a=mi[col].dropna(); b=nm[col].dropna()
    rows.append({"Variable":label,
        "Minier":f"{a.mean():.{dec}f} ({a.std():.{dec}f})",
        "Non-minier":f"{b.mean():.{dec}f} ({b.std():.{dec}f})",
        "p":mw(a,b)})
def add_bin(label,col):
    a=mi[col].dropna(); b=nm[col].dropna()
    # chi2 on binary
    ct=pd.crosstab(df["statut"],df[col])
    try: _,p,_,_=stats.chi2_contingency(ct)
    except: p=np.nan
    rows.append({"Variable":label,
        "Minier":f"{100*a.mean():.1f}%",
        "Non-minier":f"{100*b.mean():.1f}%","p":p})

add_num("Taille du ménage","taille")
add_num("Âge du chef de ménage (ans)","age_cm_num")
add_bin("Chef de ménage homme","cm_homme")
add_bin("Chef de ménage alphabétisé","cm_alpha")
add_bin("Agriculture = revenu principal","agri_principal")
add_bin("Achat au marché = source alim.","achat_marche")
add_bin("Possède du bétail","betail")
add_num("Repas par jour","repas_jour")
add_num("SCA","SCA"); add_num("HDDS","HDDS"); add_num("rCSI","rCSI")

t1=pd.DataFrame(rows)
def star(p):
    if pd.isna(p): return ""
    return "***" if p<0.001 else "**" if p<0.01 else "*" if p<0.05 else "ns"
t1["signif"]=t1["p"].apply(star)
t1["p_fmt"]=t1["p"].apply(lambda p: "<0,001" if p<0.001 else f"{p:.3f}".replace(".",","))
t1.to_csv(OUT/"table1.csv",index=False)
print("=== TABLE 1 ===")
print(t1[["Variable","Minier","Non-minier","p_fmt","signif"]].to_string(index=False))

# ---------- Distributions par classe ----------
print("\n=== Classes SCA ===")
ct=pd.crosstab(df["statut"],df["SCA_classe"],normalize="index")*100
print(ct.round(1))
p,c,dof=chi2("SCA_classe"); print(f"chi2={c:.2f} p={p:.4g} dof={dof}")

print("\n=== LCS ===")
ct2=pd.crosstab(df["statut"],df["LCS"],normalize="index")*100
print(ct2.round(1))
p,c,dof=chi2("LCS"); print(f"chi2={c:.2f} p={p:.4g} dof={dof}")

# ---------- Par village (hétérogénéité intra-groupe) ----------
print("\n=== Moyennes par village ===")
pv=df.groupby("village").agg(n=("id","size"),SCA=("SCA","mean"),HDDS=("HDDS","mean"),
    rCSI=("rCSI","mean"),pct_pauvre=("SCA_classe",lambda s:100*(s=="Pauvre").mean())).round(2)
print(pv)
pv.to_csv(OUT/"par_village.csv")

# ---------- Corrélations entre indicateurs ----------
print("\n=== Corrélations (Spearman) ===")
corr=df[["SCA","HDDS","rCSI","taille","age_cm_num"]].corr(method="spearman")
print(corr.round(2))
corr.to_csv(OUT/"correlations.csv")

json.dump({"table1":t1.to_dict("records"),
           "sca_classe":ct.round(1).to_dict(),
           "lcs":ct2.round(1).to_dict(),
           "par_village":pv.reset_index().to_dict("records")},
          open(OUT/"descriptive2.json","w",encoding="utf-8"),ensure_ascii=False,indent=2,default=float)
print("\nOK descriptive2")
