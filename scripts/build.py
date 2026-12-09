import openpyxl, numpy as np, json, sys
A='sources/SynthesTriplScotch2021_23_TCDmub_pour_MODELE_FINAL.xlsx'
B='sources/FICHIER_AG_VIT_du_7_7_26_Copie_de_BdD_TriplScotch2021_23-V2.xlsx'
def sheet(path,name):
    ws=openpyxl.load_workbook(path,data_only=True)[name]
    rows=list(ws.iter_rows(values_only=True))
    h=[str(x).strip() if x is not None else None for x in rows[0]]
    return h,[r for r in rows[1:] if r[h.index('Select')]==1]
num=lambda v: float(v) if isinstance(v,(int,float)) and not isinstance(v,bool) else None

hc,cro=sheet(A,'Croissance'); hk,cmp_=sheet(A,'CompoCarcas'); hq,qv=sheet(A,'QualitéViande'); ha,ag=sheet(B,'AG viande')
K={r[hk.index('NumAnimal')]:r for r in cmp_}; Q={r[hq.index('NumAnimal')]:r for r in qv}; G={r[ha.index('NumAnimal')]:r for r in ag}
pc=[(int(x[4:-1]),i) for i,x in enumerate(hc) if x and x.startswith('Pds_') and x.endswith('j')]
recs=[]; gmq_info=[]
for r in cro:
    n=r[hc.index('NumAnimal')]
    w=[(d,num(r[i])) for d,i in pc if num(r[i]) is not None]
    last=w[-5:]; x=np.array([a for a,_ in last]); y=np.array([b for _,b in last])
    slope=np.polyfit(x,y,1)[0]
    gmq_info.append((n,x[0],x[-1],len(last)))
    k,q,g=K[n],Q[n],G[n]
    rec=dict(NumAnimal=n, Campagne=r[hc.index('CmpgNais')], Croisement=str(r[hc.index('Racex17')]).replace('*','x'),
             Sexe=k[hk.index('Sexe')],
             PV=num(r[hc.index('PdsAbat')]), GMQ=round(float(slope),4),
             Carcasse=num(k[hk.index('Cold_carcass_Weight (fiscal)')]),
             Cisaillement=num(q[hq.index('cis_F_cooked_LT')]))
    for c in ['Tend_init','Tend_glob','Jutos_init','Jutos_ glob','Flav_typ','Flav_anor','Res_mast']:
        rec[c.replace(' ','')]=num(q[hq.index(c)])
    for key,c in [('AGS','S AGS %'),('AGMI','S AGMI %'),('AGPI','S AGPI %'),('Lipides','Lipides totaux mg'),
                  ('n6n3','AGPI n-6 / AGPI n-3'),('C182C183','C18:2 n-6 / C18:3 n-3'),('VitA','Vit A µg/g frais'),('VitE','Vit E µg/g frais')]:
        rec[key]=num(g[ha.index(c)])
    recs.append(rec)
# consistency checks
print('n',len(recs))
spans=sorted(set(b-a for _,a,b,_ in gmq_info)); print('GMQ spans (days)',spans, 'points',set(p for *_,p in gmq_info))
print('last weighing age range',min(b for _,_,b,_ in gmq_info),max(b for _,_,b,_ in gmq_info))
for k in recs[0]:
    if k in('NumAnimal','Campagne','Croisement','Sexe'): continue
    v=[r[k] for r in recs if r[k] is not None]; miss=[r['NumAnimal'] for r in recs if r[k] is None]
    print('%-12s n=%d min=%.3f max=%.3f mean=%.3f missing=%s'%(k,len(v),min(v),max(v),np.mean(v),miss))
# weight vs date sanity: sex/campaign counts
from collections import Counter
print(Counter((r['Croisement'],r['Sexe']) for r in recs)); print(Counter(r['Campagne'] for r in recs))
json.dump(recs,open('out/data.json','w'),ensure_ascii=False)
