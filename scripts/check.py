import asyncio, json, warnings, numpy as np
warnings.filterwarnings('ignore')
import pandas as pd, statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm
from statsmodels.stats.multitest import multipletests
from playwright.async_api import async_playwright
M=json.load(open('out/models.json')); B=json.load(open('scripts/bounds.json')); D=pd.DataFrame(json.load(open('out/data_clean.json')))
def des(x,b): return None if x is None or (isinstance(x,float) and np.isnan(x)) else min(1,max(0,(x-b['lo'])/(b['hi']-b['lo'])))
def gm(v):
    ok=[x for x in v if x is not None]
    if len(ok)*2<len(v) or not ok: return np.nan
    return 0.0 if min(ok)<=0 else float(np.exp(np.mean(np.log(ok))))
def py_padj(off=set(),pair=None):
    ps=[]
    for d in ['perf','carc','senso','nutri']:
        bs=[b for b in B if b['dim']==d and b['key'] not in off]
        y=D.apply(lambda r: gm([des(r[b['key']] if pd.notna(r[b['key']]) else None,b) for b in bs]),axis=1)
        df=D.assign(y=y).dropna(subset=['y'])
        if pair is None:
            m=smf.ols('y ~ C(Croisement)+C(Sexe)+C(Lot)',data=df).fit(); ps.append(anova_lm(m,typ=2).iloc[0]['PR(>F)'])
        else:
            a,b=pair; m=smf.ols(f'y ~ C(Croisement, Treatment("{a}"))+C(Sexe)+C(Lot)',data=df).fit(); ps.append(m.pvalues[f'C(Croisement, Treatment("{a}"))[T.{b}]'])
    return list(multipletests(ps,method='fdr_bh')[1])
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(); pg=await br.new_page(viewport={'width':1280,'height':900})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto(__import__('pathlib').Path('index.html').resolve().as_uri()); await pg.wait_for_timeout(300)
        get=lambda: pg.evaluate("(()=>{const P=window.__ts.PADJ();return ['perf','carc','senso','nutri'].map(k=>P[k])})()")
        js=await get(); py=py_padj(); print('default global', np.round(js,5), np.round(py,5))
        await pg.evaluate("window.__ts.setSel(['15x17','66x17'])"); js=await get(); py=py_padj(pair=('15x17','66x17')); print('pair J-H', np.round(js,5), np.round(py,5))
        await pg.evaluate("window.__ts.setSel(['15x17','56x17','66x17'])")
        for k in ['Tend_glob','Flav_typ','VitA']: await pg.evaluate(f"window.__ts.setOn('{k}',false)")
        js=await get(); py=py_padj(off={'Tend_glob','Flav_typ','VitA'}); print('toggled', np.round(js,5), np.round(py,5))
        val=await pg.evaluate("window.__ts.VAL")
        mm=M['models']; L=M['lots']
        def pr(k,c,sx,g):
            m=mm[k]; x=[1,c=='56x17',c=='66x17',sx=='M']+[1/len(L)]*(len(L)-1)+([g] if m['gmq'] else []); return float(np.dot(x,m['b']))
        dv=max(abs(val[c][k]-np.mean([pr(k,c,s,M['gmqByProfile'][c+'|'+s][0]) for s in 'FM'])) for c in val for k in mm)
        print('VAL max diff vs python',dv)
        print('errors',[e for e in errs if 'fonts' not in e])
        for k in ['Tend_glob','Flav_typ','VitA']: await pg.evaluate(f"window.__ts.setOn('{k}',true)")
        await pg.click('details[data-k=senso] summary'); await pg.wait_for_timeout(150)
        await pg.click('details[data-k=senso] input[data-k=Flav_anor]'); await pg.wait_for_timeout(150)
        print('still open after toggle:',await pg.evaluate("document.querySelector('details[data-k=senso]').open"))
        m=await br.new_page(viewport={'width':390,'height':844}); await m.goto(__import__('pathlib').Path('index.html').resolve().as_uri())
        await m.click('details[data-k=nutri] summary')
        print('mobile w',await m.evaluate('document.documentElement.scrollWidth'),await m.evaluate("[...document.querySelectorAll('.dim')].map(c=>c.scrollWidth-c.clientWidth)"))
        await br.close()
asyncio.run(main())
