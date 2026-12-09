import json, numpy as np
from scipy import stats
D=json.load(open('out/data_clean.json')); B=json.load(open('scripts/bounds.json'))
LOTS=sorted(set(r['Lot'] for r in D))  # lot d'abattage, le premier sert de reference
def design(r,gmq): 
    x=[1,r['Croisement']=='56x17',r['Croisement']=='66x17',r['Sexe']=='M']+[r['Lot']==l for l in LOTS[1:]]
    return x+([r['GMQ']] if gmq else [])
def fit(y,gmq):
    rr=[r for r in D if r[y] is not None]
    X=np.array([design(r,gmq) for r in rr],float); Y=np.array([r[y] for r in rr])
    XtXi=np.linalg.inv(X.T@X); b=XtXi@X.T@Y; e=Y-X@b; df=len(Y)-X.shape[1]; s2=e@e/df
    se=np.sqrt(np.diag(s2*XtXi)); p=2*stats.t.sf(abs(b/se),df)
    return dict(b=b.tolist(),XtXi=XtXi.tolist(),s2=float(s2),df=int(df),t80=float(stats.t.ppf(0.9,df)),n=len(Y)),p
keys=[b['key'] for b in B if b['key']!='GMQ']
pg={k:fit(k,True)[1][-1] for k in keys}
# FDR (Benjamini-Hochberg) sur les 18 tests de l'effet du GMQ
from statsmodels.stats.multitest import multipletests
order=sorted(keys,key=lambda k:pg[k]); adj=multipletests([pg[k] for k in order],method='fdr_bh')[1]
keep={k for k,a in zip(order,adj) if a<0.05}
print('GMQ effects retained (FDR):',keep, {k:round(pg[k],4) for k in order[:5]})
M={}
for k in keys:
    mod,p=fit(k,k in keep); mod['gmq']=k in keep; M[k]=mod
# check predictions: herd-average profile
def pred(k,cro,sx,g):
    m=M[k]; x=[1,cro=='56x17',cro=='66x17',sx=='M']+[1/len(LOTS)]*(len(LOTS)-1)+([g] if m['gmq'] else []); x=np.array(x,float)
    mu=x@np.array(m['b']); se=np.sqrt(m['s2']*(1+x@np.array(m['XtXi'])@x)); return mu,mu-m['t80']*se,mu+m['t80']*se
for cro in ['15x17','56x17','66x17']:
    for sx in ['F','M']:
        g=np.mean([r['GMQ'] for r in D if r['Croisement']==cro and r['Sexe']==sx])
        print(cro,sx,'GMQobs=%.2f'%g,' '.join('%s=%.1f'%(k,pred(k,cro,sx,g)[0]) for k in ['PV','Carcasse','Tend_glob','Jutos_glob','Flav_typ','AGS','VitE']))
print('Carcasse 66x17 M at GMQ 0.8 / 1.6:',[round(pred('Carcasse','66x17','M',g)[0],1) for g in (0.8,1.6)], 'PI80 width', round(pred('Carcasse','66x17','M',1.06)[2]-pred('Carcasse','66x17','M',1.06)[1],1))
gq={}
for cro in ['15x17','56x17','66x17']:
    for sx in ['F','M']:
        v=[r['GMQ'] for r in D if r['Croisement']==cro and r['Sexe']==sx]; gq[cro+'|'+sx]=[float(np.mean(v)),float(min(v)),float(max(v)),len(v)]
json.dump(dict(models=M,lots=LOTS,gmqRange=[float(min(r['GMQ'] for r in D)),float(max(r['GMQ'] for r in D))],gmqByProfile=gq),open('out/models.json','w'))
print(gq)
