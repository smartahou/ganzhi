import json
for fn in ['research/liuren_kegjing_cases_20261205.json','research/liuren_bifa_20261205.json','research/liuren_8640_tianjiang_20261204.json']:
    print('===',fn)
    d=json.load(open(fn,encoding='utf-8'))
    print(type(d), list(d.keys())[:12] if isinstance(d,dict) else len(d))
    if isinstance(d,dict):
        for k,v in d.items():
            if isinstance(v,list): print(' ',k,'list',len(v))
            elif isinstance(v,dict): print(' ',k,'dict keys',list(v.keys())[:8])
            else: print(' ',k,'=',str(v)[:200])
    print(str(d)[:1200])
