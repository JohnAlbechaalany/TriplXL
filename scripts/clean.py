import json
D=json.load(open('out/data.json'))
REMOVED_ANIMALS={3447:"Pas d'analyse d'acides gras (6 des 8 variables nutritionnelles manquantes)"}
REMOVED_VALUES=[(4712,'VitA',"Valeur très élevée (0,314 µg/g), isolée : la suivante est à 0,131 ; non expliquée par les autres mesures"),
 (4718,'VitA',"Valeur très élevée (0,205 µg/g), isolée : la suivante est à 0,131 ; non expliquée par les autres mesures"),
 (4706,'VitA',"Valeur au plancher (0,0049 µg/g), identique à deux autres : probable limite de détection"),
 (4711,'VitA',"Valeur au plancher (0,0049 µg/g), identique à deux autres : probable limite de détection"),
 (4748,'VitA',"Valeur au plancher (0,0048 µg/g), identique à deux autres : probable limite de détection")]
log=[]
C=[r for r in D if r['NumAnimal'] not in REMOVED_ANIMALS]
for n,k,why in REMOVED_VALUES:
    r=next(r for r in C if r['NumAnimal']==n); log.append(dict(NumAnimal=n,Variable=k,Valeur=r[k],Raison=why)); r[k]=None
for n,why in REMOVED_ANIMALS.items(): log.insert(0,dict(NumAnimal=n,Variable='Animal entier',Valeur=None,Raison=why))
json.dump(C,open('out/data_clean.json','w'),ensure_ascii=False); json.dump(log,open('out/removed.json','w'),ensure_ascii=False)
print(len(C),len(log))
