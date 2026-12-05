import json, os
files = {
 'stats':'research/historical_stats_v2_20261205.json',
 'jdn':'research/jdn_calendar_audit_20261205.json',
 'six':'research/zeri_sixgrade_20261205.json',
 'qcont':'research/qimen_continuous_20261205.json',
 'qzg':'research/qimen_zhigui_cases_20261205.json',
 'lr03':'research/liuren_shehai_v03_20261205.json',
}
for k,f in files.items():
    d=json.load(open(f,encoding='utf-8')); print(k,'ok',os.path.getsize(f))
s=json.load(open(files['stats'],encoding='utf-8'))
print('stats S1',s['scenarios']['S1_actual_only']['北宋'],s['scenarios']['S1_actual_only']['南宋'],s['scenarios']['S1_actual_only']['effect'])
q=json.load(open(files['qzg'],encoding='utf-8'))
print('qzg summary',q['summary'])
print('qzg prop',{k:v for k,v in q['propagation'].items() if k!='rows'})
l=json.load(open(files['lr03'],encoding='utf-8'))
print('lr03 best',l['best']['sets'][0]['key'],l['best']['sets'][0]['case_matches'],l['best']['sets'][0]['changed_regular'])
print('author cases',l['author_cases_n'])
print('six jaccard',l if False else json.load(open(files['six'],encoding='utf-8'))['jaccard_comparison'])
