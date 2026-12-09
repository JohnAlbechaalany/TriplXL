import json, warnings, itertools
warnings.filterwarnings('ignore')
import pandas as pd, statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests
D=pd.DataFrame(json.load(open('out/scored.json'))); B=json.load(open('scripts/bounds.json'))
for c in ['perf','carc','senso','nutri']: D[c]=D[c].astype(float)
D['lot']=D['Lot']
dims=['perf','carc','senso','nutri']; vars_=[b['key'] for b in B]
CROS=['15x17','56x17','66x17']
def pair_p(v,a,b):
    d=D[[v,'Croisement','Sexe','lot']].dropna().rename(columns={v:'y'})
    m=smf.ols(f'y ~ C(Croisement, Treatment("{a}")) + C(Sexe) + C(lot)',data=d).fit()
    return float(m.pvalues[f'C(Croisement, Treatment("{a}"))[T.{b}]'])
P={}
for a,b in itertools.combinations(CROS,2):
    k=a+'|'+b; P[k]={}
    for group in (dims,vars_):
        ps=[pair_p(v,a,b) for v in group]; adj=multipletests(ps,method='fdr_bh')[1]
        for v,x in zip(group,adj): P[k][v]=float(x)
M=json.load(open('out/models.json')); M['sigPair']=P; json.dump(M,open('out/models.json','w'))
for k,v in P.items(): print(k,{d:round(v[d],4) for d in dims},'| PV',round(v['PV'],4),'Tend_glob',round(v['Tend_glob'],3))
