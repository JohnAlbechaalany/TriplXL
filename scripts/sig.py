import json, warnings
warnings.filterwarnings('ignore')
import pandas as pd, statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm
from statsmodels.stats.multitest import multipletests
D=pd.DataFrame(json.load(open('out/scored.json'))); B=json.load(open('scripts/bounds.json'))
for c in ['perf','carc','senso','nutri']: D[c]=D[c].astype(float)
D['cro']=D['Croisement']; D['lot']=D['Lot']
def test(v):
    d=D[[v,'cro','Sexe','lot']].dropna().rename(columns={v:'y'})
    m=smf.ols('y ~ C(cro, Treatment("15x17")) + C(Sexe) + C(lot)',data=d).fit()
    m2=smf.ols('y ~ C(cro, Treatment("56x17")) + C(Sexe) + C(lot)',data=d).fit()
    p=anova_lm(m,typ=2).iloc[0]['PR(>F)']
    pairs={'15x17|56x17':m.pvalues['C(cro, Treatment("15x17"))[T.56x17]'],'15x17|66x17':m.pvalues['C(cro, Treatment("15x17"))[T.66x17]'],'56x17|66x17':m2.pvalues['C(cro, Treatment("56x17"))[T.66x17]']}
    return float(p),{k:float(x) for k,x in pairs.items()}
S={}
dims=['perf','carc','senso','nutri']; vars_=[b['key'] for b in B]
for group in (dims,vars_):
    res={v:test(v) for v in group}
    adj=multipletests([res[v][0] for v in group],method='fdr_bh')[1]
    for v,a in zip(group,adj): S[v]=dict(p=res[v][0],padj=float(a),pairs=res[v][1])
M=json.load(open('out/models.json')); M['sig']=S; json.dump(M,open('out/models.json','w'))
for k,v in S.items(): print('%-12s p=%.4f padj=%.4f'%(k,v['p'],v['padj']), {a:round(b,3) for a,b in v['pairs'].items()})

# Effets des leviers du simulateur (PV, GMQ, age) : un levier a la fois, a croisement, sexe et lot egaux ; FDR par levier
import numpy as np
A=pd.DataFrame(json.load(open('out/data_clean_age.json'))); keys=[b['key'] for b in B]
LV={}
for L in ['PV','GMQ','Age']:
    res={}
    for k in keys:
        if k==L: continue
        d=A[[k,L,'Croisement','Sexe','Lot']].dropna().rename(columns={k:'y',L:'x'})
        m=smf.ols('y ~ C(Croisement) + C(Sexe) + C(Lot) + x',data=d).fit()
        res[k]=dict(b=float(m.params['x']),p=float(m.pvalues['x']),se=float(m.bse['x']))
    adj=multipletests([res[k]['p'] for k in res],method='fdr_bh')[1]
    for k,a in zip(res,adj): res[k]['padj']=float(a)
    LV[L]=res
R={c:{L:[float(g[L].min()),float(g[L].max()),float(g.groupby('Sexe')[L].mean().mean())] for L in ['PV','GMQ','Age']} for c,g in A.groupby('Croisement')}
M=json.load(open('out/models.json')); M['levers']=LV; M['leverRange']=R; json.dump(M,open('out/models.json','w'))
for L,v in LV.items(): print('levier',L,{k:(round(x['b'],3),round(x['padj'],4)) for k,x in v.items() if x['padj']<0.05})
