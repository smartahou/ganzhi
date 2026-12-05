import json
p=json.load(open('research/tang_song_zeri_corpus_20261205.json',encoding='utf-8'))
s=p['stats']
for k in ['shensha_reproduction_paper_month','huanghei_reproduction_paper_month','rule_versions','event_type_composition','period_stratified_permutation','by_20year','yuesha_cancel_sensitivity','mingtang_rule_sets']:
    print('\n===',k,'===')
    print(json.dumps(s[k],ensure_ascii=False,indent=1))
