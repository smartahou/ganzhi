import json
p=json.load(open('research/tang_song_zeri_corpus_20261205.json',encoding='utf-8'))
S=p['song_events']
print('=== xingming mismatches ===')
for e in S:
    if e.get('xingming_match') is False:
        print(e['id'], 'paper',e['paper']['xingming_month'],'calc',e['xingming_month_calc'],
              'solar',e['conversion']['solar'],'gz',e['claimed_gz'],'jie',e.get('jie_record'))
print('=== huanghei mismatches ===')
for e in S:
    if e.get('huanghei_match') is False:
        print(e['id'],'paper',e['paper']['huanghei'],'calc',e['huanghei_calc'],'god',e['huanghei_god'],
              'month',e['xingming_month_calc'],'dayzhi',e['claimed_gz'][1],'ss',e['shensha_calc'])
print('=== shensha mismatches ===')
for d in p['stats']['shensha_reproduction']['detail']:
    print(d)
print('=== implied qinglong start by month (using paper huanghei) ===')
YELLOW={0,1,4,5,7,10}
GODS=['青龙','明堂','天刑','朱雀','金匮','天德','白虎','玉堂','天牢','玄武','司命','勾陈']
from collections import defaultdict,Counter
by=defaultdict(Counter)
for e in S:
    if e['paper']['huanghei'] not in ('黄','黑'): continue
    m=e['xingming_month_calc']; z='子丑寅卯辰巳午未申酉戌亥'.index(e['claimed_gz'][1])
    ok=[]
    for start in range(12):
        gi=(z-start)%12
        lab='黄' if gi in YELLOW else '黑'
        if lab==e['paper']['huanghei']:
            ok.append(start)
    by[m][tuple(ok)]+=1
for m in sorted(by):
    print(m,by[m].most_common(4))
