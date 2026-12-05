import json
p=json.load(open('research/qimen_chaijie_20261205.json',encoding='utf-8'))
print(json.dumps(p['plate_propagation'],ensure_ascii=False,indent=1)[:3000])
print('--- by_term sample ---')
print(json.dumps(p['diff_2024_2043']['by_term'],ensure_ascii=False,indent=1)[:2000])
