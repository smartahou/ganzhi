import json, sys

path = sys.argv[1]
d = json.load(open(path, encoding='utf-8-sig'))
if isinstance(d, dict) and 'cases' in d:
    cases = d['cases']
else:
    cases = d
cids = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
for c in cases:
    cid = c.get('cid') or c.get('case_id') or c.get('id')
    if cids and cid not in cids:
        continue
    print('='*30, cid)
    print(json.dumps(c, ensure_ascii=False, indent=1))
