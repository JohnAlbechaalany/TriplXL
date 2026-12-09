"""Ajoute le lot d'abattage (Date abattage) et l'age a l'abattage (Age abattage, en mois) depuis la feuille Croissance.
Ecrit out/data_clean.json (complete) et out/data_clean_age.json (utilise par la plateforme)."""
import openpyxl, json
A='sources/SynthesTriplScotch2021_23_TCDmub_pour_MODELE_FINAL.xlsx'
ws=openpyxl.load_workbook(A,data_only=True)['Croissance']
rows=list(ws.iter_rows(values_only=True)); h=[str(x).strip() if x is not None else None for x in rows[0]]
R={r[h.index('NumAnimal')]:r for r in rows[1:]}
D=json.load(open('out/data_clean.json'))
for r in D:
    s=R[r['NumAnimal']]
    r['Lot']=s[h.index('Date abattage')].strftime('%Y-%m-%d')
    r['Age']=s[h.index('Age abattage')]/30.44   # jours -> mois
json.dump(D,open('out/data_clean.json','w'),ensure_ascii=False)
json.dump(D,open('out/data_clean_age.json','w'),ensure_ascii=False)
print(len(D),'animaux ; lots :',sorted(set(r['Lot'] for r in D)))
