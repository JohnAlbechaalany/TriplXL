import json, numpy as np
from scipy import stats
D=json.load(open('out/data_clean.json')); B=json.load(open('scripts/bounds.json'))
DIMS=['perf','carc','senso','nutri']; NAMES={'perf':'Performances','carc':'Composition carcasse','senso':'Qualité sensorielle','nutri':'Qualité nutritionnelle'}
def des(x,b):
    if x is None: return None
    return float(min(1,max(0,(x-b['lo'])/(b['hi']-b['lo']))))
for r in D:
    r['d']={b['key']:des(r[b['key']],b) for b in B}
    for dm in DIMS:
        vs=[r['d'][b['key']] for b in B if b['dim']==dm]
        ok=[v for v in vs if v is not None]
        r[dm]=None if len(ok)*2<len(vs) else (0.0 if min(ok)<=0 else float(np.exp(np.mean(np.log(ok)))))
print('== Désirabilités par variable (min / moyenne / max ; n plafonnés à 1 ; n à 0)')
for b in B:
    v=np.array([r['d'][b['key']] for r in D if r['d'][b['key']] is not None])
    print('%-12s %-6s %.2f / %.2f / %.2f  cap1=%d zero=%d  sd=%.3f'%(b['key'],b['dim'],v.min(),v.mean(),v.max(),(v>=1).sum(),(v<=0).sum(),v.std()))
print('== Dimensions')
M=np.array([[r[d] if r[d] is not None else np.nan for d in DIMS] for r in D])
for j,d in enumerate(DIMS):
    v=M[:,j][~np.isnan(M[:,j])]; print('%-6s n=%d min %.3f mean %.3f max %.3f sd %.3f'%(d,len(v),v.min(),v.mean(),v.max(),v.std()))
print('== Corrélations entre dimensions (Pearson, n, p)')
for i in range(4):
    for j in range(i+1,4):
        m=~np.isnan(M[:,i])&~np.isnan(M[:,j]); r,p=stats.pearsonr(M[m,i],M[m,j]); rs,ps=stats.spearmanr(M[m,i],M[m,j])
        print('%-6s x %-6s r=%+.2f p=%.4f  rho=%+.2f'%(DIMS[i],DIMS[j],r,p,rs))
# Pareto among complete animals
ok=[r for r in D if all(r[d] is not None for d in DIMS)]
def dom(a,b): return all(b[d]>=a[d] for d in DIMS) and any(b[d]>a[d] for d in DIMS)
par=[r for r in ok if not any(dom(r,o) for o in ok if o is not r)]
print('== Pareto: %d animaux non dominés sur %d'%(len(par),len(ok)))
for r in sorted(par,key=lambda r:-np.exp(np.mean(np.log([r[d] for d in DIMS])))): print('  ',r['NumAnimal'],r['Croisement'],r['Sexe'],r['Campagne'],' '.join('%.2f'%r[d] for d in DIMS))
# group means
import collections
for g in ['Croisement','Sexe','Campagne']:
    print('== par',g)
    by=collections.defaultdict(list)
    for r in D: by[r[g]].append(r)
    for k in sorted(by):
        print('  %-6s n=%2d '%(k,len(by[k]))+' '.join('%s=%.3f'%(d,np.nanmean([r[d] if r[d] is not None else np.nan for r in by[k]])) for d in DIMS))
    for d in DIMS:
        groups=[[r[d] for r in by[k] if r[d] is not None] for k in sorted(by)]
        print('   KW %s p=%.4f'%(d,stats.kruskal(*groups).pvalue))
json.dump(D,open('out/scored.json','w'),ensure_ascii=False)
