# -*- coding: utf-8 -*-
"""存量事件干支日审计：凡 original_date.ganzhi_day_in_source 非空者，
用 JDN 复算其存储（推算格里）日期的日干支，与史料干支比对。
另扫描 orig 文本中的「X日」干支模式做补充线索（仅提示，不自动改档）。
输出 tools/ganzhi_day_audit_out.txt。"""
import io
import json
import re
import sys

sys.path.insert(0, 'tools')
import adapter_sxwnl as A

d = json.load(open('events.sample.json', encoding='utf-8'))
out = []
def P(*a): out.append(' '.join(str(x) for x in a))

audited = bad = 0
P('== 一、ganzhi_day_in_source 已录事件复算 ==')
for e in d['events']:
    src_gz = e['original_date'].get('ganzhi_day_in_source')
    if not src_gz:
        continue
    st = e['gregorian']['start']
    if not (st.get('year') and st.get('month') and st.get('day')):
        P(e['id'], '日期非日精度，跳过')
        continue
    day = A.day_from_greg(st['year'], st['month'], st['day'])
    gz = A.gz_of(day)
    audited += 1
    ok = (gz == src_gz)
    if not ok:
        bad += 1
    P(e['id'], e['name'], '存储:', (st['year'], st['month'], st['day']),
      '复算日干支:', gz, '史料:', src_gz, '一致:', ok)
P('小计: 审计', audited, '条, 不一致', bad, '条')

GAN = '甲乙丙丁戊己庚辛壬癸'
ZHI = '子丑寅卯辰巳午未申酉戌亥'
pat = re.compile('[' + GAN + '][' + ZHI + ']')
P('')
P('== 二、orig 文本中的干支线索（提示项，不自动改档）==')
for e in d['events']:
    m = pat.findall(e['original_date']['text'])
    if m:
        st = e['gregorian']['start']
        extra = ''
        if st.get('year') and st.get('month') and st.get('day'):
            gz = A.gz_of(A.day_from_greg(st['year'], st['month'], st['day']))
            extra = ' 存储日复算日干支:' + gz
        P(e['id'], e['name'], 'orig:', e['original_date']['text'], '| 干支:', ','.join(m), extra,
          '| 已录ganzhi_day:', e['original_date'].get('ganzhi_day_in_source'))

io.open('tools/ganzhi_day_audit_out.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
