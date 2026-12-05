import json
d=json.load(open('research/liuren_kegjing_cases_20261205.json',encoding='utf-8'))
for c in d['cases']:
    if c['ke'] in ('知一课','别责课') and c.get('stated_sanc') is None:
        print('\n===',c['ke'],c['day'],c['shi'],c['jiang'],'d',c['d'],'rule',c['rule'])
        print('sentence',str(c.get('sentence'))[:300])
        print('lessons')
        for l in c['lessons']:
            print('  ',l)
        print('computed',c.get('computed_sanc'),'stated',c.get('stated_sanc'),'grid',c.get('grid_sanc'))
