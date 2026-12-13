#!/usr/bin/env python3
"""Audit de la qualité des données — 485 questionnaires."""
import openpyxl, json
from pathlib import Path
from collections import Counter

SRC = Path("/mnt/user-data/attachments/767ae820-d6f0-52d9-b077-019aa28b126c/e10be1bb-Questionnaire_m_nage_2026_MSANBRUTE_1.xlsx")
OUT = Path("/home/claude/out"); OUT.mkdir(exist_ok=True)
wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
ws = wb.active
rows = list(ws.iter_rows(values_only=True))
H = rows[0]; D = rows[1:]
def norm(v): return v.strip() if isinstance(v,str) else v

audit = {}

# --- 1. Dimensions & doublons ---
n_total = len(D)
# village valid
MINER_V={"Ngaouyanga","Nguessek Tat"}; NONMINER_V={"Sassa Mbersi","Wack"}
valid = [r for r in D if norm(r[9]) in (MINER_V|NONMINER_V)]
audit["n_lignes_brutes"]=n_total
audit["n_lignes_valides"]=len(valid)
audit["n_exclues_village_manquant"]=n_total-len(valid)

# duplicate UUID / rootUuid
uuids=[norm(r[290]) for r in D if norm(r[290])]
audit["uuid_dupliques"]=sum(c-1 for c in Counter(uuids).values() if c>1)
# potential duplicate records (same village + same respondent profile + same hh size)
sig=Counter()
for r in valid:
    key=(norm(r[9]),norm(r[13]),norm(r[22]),norm(r[17]))  # village,nom,taille,sexe CM
    sig[key]+=1
audit["doublons_potentiels_profil"]=sum(c-1 for c in sig.values() if c>1)

# --- 2. Complétude des variables clés ---
key_cols={
 "Village":9,"Statut site(11)":11,"Sexe CM":17,"Age CM":18,"Instruction CM":20,
 "Taille menage":22,"Source revenu 1":35,"SCA 8.1 cereales":188,
 "rCSI 10.2":231,"Provenance aliments":114,
}
completude={}
for name,c in key_cols.items():
    filled=sum(1 for r in valid if norm(r[c]) not in (None,""))
    completude[name]=round(100*filled/len(valid),1)
audit["completude_pct"]=completude

# --- 3. Valeurs hors bornes ---
oob={}
# 7-day frequencies must be 0..7 : SCA cols and rCSI cols
freq_cols=[188,191,192,194,195,199,202,204,206,231,232,233,234,235,236]
cnt_oob=0; cnt_checked=0
for r in valid:
    for c in freq_cols:
        v=norm(r[c])
        if v in (None,""): continue
        try: f=float(v)
        except: cnt_oob+=1; continue
        cnt_checked+=1
        if f<0 or f>7: cnt_oob+=1
oob["freq_7j_hors_0_7"]=cnt_oob
oob["freq_7j_verifiees"]=cnt_checked
# household size plausibility
sizes=[]
for r in valid:
    try: sizes.append(float(r[22]))
    except: pass
oob["taille_menage_min"]=min(sizes); oob["taille_menage_max"]=max(sizes)
oob["taille_menage_sup_20"]=sum(1 for s in sizes if s>20)
audit["valeurs_hors_bornes"]=oob

# --- 4. Cohérence des réponses multi-colonnes (ex: % revenu somme ~100) ---
# cols 37,40,43 are % contributions of income sources 1,2,3
inc_sum_issues=0; inc_checked=0
for r in valid:
    vals=[]
    for c in (37,40,43):
        v=norm(r[c])
        try: vals.append(float(v))
        except: pass
    if len(vals)>=1 and sum(vals)>0:
        inc_checked+=1
        if sum(vals)>100.5: inc_sum_issues+=1
audit["revenu_pct_somme_sup_100"]={"cas":inc_sum_issues,"verifies":inc_checked}

# --- 5. Skip patterns (section minière posée seulement en villages miniers) ---
# col 185 (perte terres) answered mostly by miniers
ans_185_mi=sum(1 for r in valid if norm(r[9]) in MINER_V and norm(r[185]) not in (None,""))
ans_185_nm=sum(1 for r in valid if norm(r[9]) in NONMINER_V and norm(r[185]) not in (None,""))
audit["skip_pattern_section7"]={
 "perte_terres_repondu_miniers":ans_185_mi,
 "perte_terres_repondu_non_miniers":ans_185_nm,
 "note":"Section 7 (minière) pertinente surtout pour villages miniers — skip pattern attendu"
}

# --- 6. Cohérence SCA: valeurs 'Oui/Non' bien codées dans items 'hier' ---
hier_cols=[189,190,193,196,197,198,200,201,203,205,207]
bad_yn=0; checked_yn=0
for r in valid:
    for c in hier_cols:
        v=norm(r[c])
        if v in (None,""): continue
        checked_yn+=1
        if str(v).strip().lower() not in ("oui","non"): bad_yn+=1
audit["items_hier_codage"]={"valeurs_non_OuiNon":bad_yn,"verifiees":checked_yn}

print(json.dumps(audit, ensure_ascii=False, indent=2, default=float))
json.dump(audit, open(OUT/"audit.json","w",encoding="utf-8"), ensure_ascii=False, indent=2, default=float)
print("\nOK audit")
