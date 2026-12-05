import json
for fn in ['research/liuren_unify_compare_20261216.json','research/liuren_beze_audit_20261216.json']:
    try:
        d=json.load(open(fn,encoding='utf-8'))
        print('===',fn)
        if isinstance(d,dict):
            for k,v in d.items():
                if isinstance(v,(str,int,float)): print(' ',k,'=',v)
                elif isinstance(v,list): print(' ',k,'list',len(v))
                elif isinstance(v,dict): print(' ',k,'dict',list(v.keys())[:10])
        print(str(d)[:1500])
    except Exception as e: print(fn,e)
