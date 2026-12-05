import json
p=json.load(open('research/qimen_chaijie_20261205.json',encoding='utf-8'))
m=p['layer_propagation_matrix']
for dun in ('yang','yin'):
    d=m[dun]
    print(dun,'n',d['n'],'door_inv',d['door_inv'],round(d['door_inv']/d['n'],3),
          'star_inv',d['star_inv'],round(d['star_inv']/d['n'],3),
          'god_inv',d['god_inv'],round(d['god_inv']/d['n'],3))
    for k,v in d['by_delta'].items():
        print('  delta',k,'door',v['door_inv'],'star',v['star_inv'],'god',v['god_inv'],'n',v['n'])
