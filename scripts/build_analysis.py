#!/usr/bin/env python3
"""Construit le jeu de données d'analyse propre (1 ligne/ménage, indicateurs + covariables)."""
import openpyxl, json
from pathlib import Path
import pandas as pd
import numpy as np

SRC = Path("/mnt/user-data/attachments/767ae820-d6f0-52d9-b077-019aa28b126c/e10be1bb-Questionnaire_m_nage_2026_MSANBRUTE_1.xlsx")
OUT = Path("/home/claude/out"); OUT.mkdir(exist_ok=True)
wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
ws = wb.active
rows = list(ws.iter_rows(values_only=True))
H = rows[0]; D = rows[1:]

def norm(v): return v.strip() if isinstance(v,str) else v
def yn(v):
    v=norm(v)
    if v is None: return np.nan
    s=str(v).strip().lower()
    if s.startswith("oui"): return 1
    if s.startswith("non"): return 0
    return np.nan
def num(v,cap=None,floor=None):
    v=norm(v)
    if v in (None,""): return np.nan
    try: f=float(v)
    except: return np.nan
    if cap is not None and f>cap: f=cap
    if floor is not None and f<floor: f=floor
    return f

MINER_V={"Ngaouyanga","Nguessek Tat"}; NONMINER_V={"Sassa Mbersi","Wack"}

SCA_MAP={188:2.0,191:3.0,192:4.0,194:4.0,195:1.0,199:1.0,202:0.5,204:0.5}
HDDS_12={"cer":[189],"rac":[190],"leg":[196,197,198],"fru":[200,201],
         "lait":[193],"huile":[203],"sucre":[205],"cond":[207]}
RCSI=[(231,1),(232,2),(233,1),(234,3),(235,1)]
LCS_STRESS=[209,211,213,215]; LCS_CRISIS=[217,219,221]; LCS_EMERG=[223,225,227]

def sca(r):
    tot=0.0; any_=False
    for c,w in SCA_MAP.items():
        v=num(r[c],cap=7,floor=0)
        if not np.isnan(v): any_=True
        else: v=0.0
        tot+=w*v
    return round(tot,1) if any_ else np.nan
def hdds(r):
    s=0; any_=False
    for g,cs in HDDS_12.items():
        vals=[yn(r[c]) for c in cs]; vals=[v for v in vals if not np.isnan(v)]
        if vals: any_=True; s+= 1 if max(vals)==1 else 0
    return s if any_ else np.nan
def rcsi(r):
    tot=0.0; any_=False
    for c,w in RCSI:
        v=num(r[c],cap=7,floor=0)
        if not np.isnan(v): any_=True
        else: v=0.0
        tot+=w*v
    return round(tot,1) if any_ else np.nan
def lcs(r):
    def ay(cs): return any(yn(r[c])==1 for c in cs)
    if ay(LCS_EMERG): return "Urgence"
    if ay(LCS_CRISIS): return "Crise"
    if ay(LCS_STRESS): return "Stress"
    return "Aucune"
def sca_class(s):
    if np.isnan(s): return np.nan
    if s<=21: return "Pauvre"
    if s<=35: return "Limite"
    return "Acceptable"

# education -> binary alphabetised
def alpha(v):
    v=norm(v)
    if v in (None,""): return np.nan
    s=str(v).lower()
    if "non alpha" in s: return 0
    if s in ("ne sait pas",): return np.nan
    return 1
# income source agricole principal
def agri_income(v):
    v=norm(v)
    if v in (None,""): return np.nan
    return 1 if "agricole" in str(v).lower() and "production" in str(v).lower() else 0

recs=[]
mid=0
for r in D:
    village=norm(r[9])
    if village not in (MINER_V|NONMINER_V): continue
    mid+=1
    status = "Minier" if village in MINER_V else "Non-minier"
    # household size: fix 0 using age-sex breakdown sum
    size=num(r[22])
    if np.isnan(size) or size==0:
        bd=sum(num(r[c]) if not np.isnan(num(r[c])) else 0 for c in range(23,35))
        size=bd if bd>0 else np.nan
    s=sca(r)
    recs.append(dict(
        id=f"MEN_{mid:03d}", village=village, minier=1 if status=="Minier" else 0,
        statut=status,
        SCA=s, SCA_classe=sca_class(s), HDDS=hdds(r), rCSI=rcsi(r), LCS=lcs(r),
        taille=size,
        cm_homme=1 if norm(r[17])=="Masculin" or str(norm(r[17])).upper().startswith("M") else (0 if norm(r[17]) not in (None,"") else np.nan),
        cm_alpha=alpha(r[20]),
        age_cm=norm(r[18]),
        agri_principal=agri_income(r[35]),
        achat_marche=1 if "Marché" in str(norm(r[114])) else (0 if norm(r[114]) not in (None,"") else np.nan),
        betail=1 if any((num(r[c])>0 if not np.isnan(num(r[c])) else False) for c in range(106,113)) else 0,
        repas_jour=num(r[230],cap=7),
    ))

df=pd.DataFrame(recs)
# age CM -> ordinal midpoint for continuous use
age_map={"<18":16,"18-27":22.5,"28-39":33.5,"40-49":44.5,"50-59":54.5,">59":65}
df["age_cm_num"]=df["age_cm"].map(age_map)

df.to_csv(OUT/"analysis.csv", index=False)
print("Lignes:", len(df))
print("\nComplétude covariables:")
for c in ["SCA","HDDS","rCSI","taille","cm_homme","cm_alpha","age_cm_num","agri_principal","achat_marche","betail"]:
    print(f"  {c:16}: {df[c].notna().sum()}/{len(df)} ({100*df[c].notna().mean():.1f}%)")
print("\nMinier:", (df.minier==1).sum(), "| Non-minier:", (df.minier==0).sum())
print("Villages:", df.village.value_counts().to_dict())
print("\nOK analysis dataset")
