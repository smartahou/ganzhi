import json
d=json.load(open('research/liuren_kegjing_cases_20261205.json',encoding='utf-8'))
print('n',d['n_cases'],'ref',d['n_with_reference'],'match',d['n_match'],'mismatch',d['n_mismatch'])
for m in d['mismatches']:
    print('\n---',m.get('volume'),m.get('ke'),m.get('day'),m.get('shi'),m.get('jiang'))
    for k in ['sentence','computed_sanc','stated_sanc','grid_sanc','rule','n','d']:
        print(' ',k,':',str(m.get(k))[:300])
print('\n=== case keys ===')
print(list(d['cases'][0].keys()))
print('\n=== by_ke ===')
print(d['by_ke'])
