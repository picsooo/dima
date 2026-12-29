#!/usr/bin/env python3
"""Reporte l'Excel rempli par Ayoub dans fiches.json : python3 importer_fiches.py fichier.xlsx"""
import sys,json,os,openpyxl
ici=os.path.dirname(os.path.abspath(__file__));F=json.load(open(ici+"/fiches.json"))
M={x["n"]:x["i"] for x in json.load(open(ici+"/machines.json"))["m"]};n=0;inconnues=set()
for m,_,c,v,*_ in openpyxl.load_workbook(sys.argv[1],data_only=True)["Données techniques"].iter_rows(min_row=2,values_only=True):
    if not m or not c or v in(None,""):continue
    if m not in M:inconnues.add(m);continue
    v=(str(v).replace(".",",") if isinstance(v,float) else str(v)).strip().replace("<","").replace(">","")
    if F.setdefault(M[m],{}).get(c)!=v:F[M[m]][c]=v;n+=1
json.dump({k:v for k,v in F.items() if v},open(ici+"/fiches.json","w"),ensure_ascii=False,indent=1);print(n,"valeurs ajoutées ou modifiées",inconnues or "")
