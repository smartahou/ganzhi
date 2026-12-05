import json
p=json.load(open('research/zeri_adjudicator_20261205.json',encoding='utf-8'))
for k in ('category_jaccard','same_day_flip'):
    print('===',k,'===')
    print(json.dumps(p[k],ensure_ascii=False,indent=1)[:4000])
