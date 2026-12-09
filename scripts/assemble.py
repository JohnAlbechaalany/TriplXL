import json,base64
D=json.load(open('out/data_clean_age.json'));B=json.load(open('scripts/bounds.json'));M=json.load(open('out/models.json'))
pass
j=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
pl='const DATA='+j(D)+';\nconst DEFAULT_BOUNDS='+j(B)+';\nconst MODELS='+j(M)+';\n'
uri=lambda f:'data:image/png;base64,'+base64.b64encode(open(f,'rb').read()).decode()
t=open('scripts/template.html').read().replace('/*DATA*/',pl).replace('/*LOGO_INRAE*/',uri('logos/inrae_teal.png')).replace('/*LOGO_BSA*/',uri('logos/bsa.png'))
open('index.html','w').write(t); print('ok',len(t))
