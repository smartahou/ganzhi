# -*- coding: utf-8 -*-
"""对 build_sample.py 中指定事件做 precision 提升（year -> month/range/day），
基于 sxtwl 逆向换算的公历区间/日。文本级改写，保留其余字段。"""
import re, io

PATH = 'tools/build_sample.py'
src = open(PATH, encoding='utf-8').read()

# id -> (prec, s, e_or_None, lunar_month, lunar_day_or_None, note)
U = {
 'EVT-0065': ('range', (221,5,10), (221,6,7), 4, None, "章武元年四月"),
 'EVT-0067': ('range', (229,5,11), (229,6,9), 4, None, "黄龙元年四月"),
 'EVT-0074': ('range', (589,1,24), (589,2,22), 1, None, "开皇九年正月"),
 'EVT-0077': ('range', (1005,1,19), (1005,2,17), 12, None, "景德元年十二月"),
 'EVT-0080': ('range', (1161,11,26), (1161,12,25), 11, None, "绍兴三十一年十一月"),
 'EVT-0082': ('range', (1276,1,25), (1276,2,23), 1, None, "德祐二年正月"),
 'EVT-0085': ('range', (1421,2,11), (1421,3,12), 1, None, "永乐十九年正月"),
 'EVT-0199': ('range', (1636,5,5), (1636,6,2), 4, None, "崇德元年四月"),
 'EVT-0166': ('range', (705,2,3), (705,3,3), 1, None, "神龙元年正月"),
 'EVT-0168': ('range', (780,2,15), (780,3,14), 1, None, "建中元年正月"),
 'EVT-0171': ('range', (835,11,28), (835,12,27), 11, None, "太和九年十一月"),
 'EVT-0172': ('range', (881,1,8), (881,2,6), 12, None, "广明元年十二月"),
 'EVT-0173': ('range', (923,11,16), (923,12,15), 10, None, "同光元年十月"),
 'EVT-0179': ('range', (1038,11,6), (1038,12,4), 10, None, "宝元元年十月"),
 'EVT-0183': ('range', (1140,8,22), (1140,9,19), 7, None, "绍兴十年七月"),
 'EVT-0184': ('range', (1211,9,16), (1211,10,15), 8, None, "太祖六年八月"),
 'EVT-0185': ('range', (1215,6,6), (1215,7,5), 5, None, "太祖十年五月"),
 'EVT-0190': ('range', (1351,6,3), (1351,7,1), 5, None, "至正十一年五月"),
 'EVT-0192': ('range', (1367,10,2), (1367,10,31), 9, None, "至正二十七年九月"),
 'EVT-0193': ('range', (1380,2,15), (1380,3,14), 1, None, "洪武十三年正月"),
 'EVT-0196': ('range', (1550,9,21), (1550,10,19), 8, None, "嘉靖二十九年八月"),
 'EVT-0240': ('range', (1303,9,20), (1303,10,18), 8, None, "大德七年八月"),
 'EVT-0243': ('range', (1067,1,24), (1067,2,22), 1, None, "治平四年正月"),
 'EVT-0247': ('range', (1487,8,28), (1487,9,25), 8, None, "成化二十三年八月"),
 'EVT-0225': ('range', (1855,7,14), (1855,8,12), 6, None, "咸丰五年六月"),
 'EVT-0198': ('range', (1619,3,16), (1619,5,13), 2, None, "万历四十七年二月至三月"),
 'EVT-0242': ('day', (1668,7,25), None, 6, 17, "康熙七年六月十七日"),
 'EVT-0248': ('day', (1799,2,7), None, 1, 3, "嘉庆四年正月初三"),
 'EVT-0252': ('day', (353,4,23), None, 3, 3, "永和九年三月初三"),
 'EVT-0256': ('day', (868,5,15), None, 4, 15, "咸通九年四月十五日"),
}

def fmt_date(t):
    return "(%d, %d, %d)" % t

def build_note(eid, prec, s, e, lm, ld, txt):
    if prec == 'day':
        return ("日期精度提升(2026-06-16)：史料载「%s」(农历%d月%d日)，经 sxtwl(寿星天文历) "
                "逆向换算(朔日/月长定月界)得推算格里历 %d-%02d-%02d；日序为史载明确日期，"
                "换算经5组已知锚点自检。原为年精度。" % (txt, lm, ld, s[0], s[1], s[2]))
    else:
        extra = ""
        if eid == 'EVT-0172':
            extra = " 广明元年十二月已跨公历881年初，故区间落于881年1-2月。"
        if eid == 'EVT-0198':
            extra = " 史载二月至三月，取两整月区间。"
        return ("日期精度提升(2026-06-16)：史料载「%s」，经 sxtwl 逆向换算得该农历月之推算格里历"
                "区间 %d-%02d-%02d～%d-%02d-%02d；仅月精度，不补足日，不按月平移为公历月。%s原为年精度。"
                % (txt, s[0], s[1], s[2], e[0], e[1], e[2], extra))

lines = src.splitlines(keepends=True)
out = []
i = 0
n = len(lines)
done = set()
while i < n:
    ln = lines[i]
    m = re.search(r'ev\(id="(EVT-\d+)"', ln)
    if m and m.group(1) in U and m.group(1) not in done:
        eid = m.group(1)
        # collect block until line ending with '),'
        blk = [ln]
        j = i
        while not lines[j].rstrip().endswith('),'):
            j += 1
            blk.append(lines[j])
        block = ''.join(blk)
        prec, s, e, lm, ld, txt = U[eid]
        # 1) date clause
        if prec == 'day':
            newclause = 'prec="day", s=%s, lunar_month=%d, lunar_day=%d, cal="gregorian",' % (fmt_date(s), lm, ld)
        else:
            newclause = 'prec="range", s=%s, e=%s, lunar_month=%d, cal="gregorian",' % (fmt_date(s), fmt_date(e), lm)
        block2 = re.sub(r'prec="year", s=\(\d+, None, None\), cal="gregorian",', newclause, block, count=1)
        if block2 == block:
            raise SystemExit("date clause not replaced for %s" % eid)
        # 2) notes
        newnote = build_note(eid, prec, s, e, lm, ld, txt)
        block3 = re.sub(r'notes="(?:[^"\\]|\\.)*"\),\s*$', 'notes="%s"),\n' % newnote, block2)
        if block3 == block2:
            raise SystemExit("notes not replaced for %s" % eid)
        out.append(block3)
        done.add(eid)
        i = j + 1
        continue
    out.append(ln)
    i += 1

if len(done) != len(U):
    raise SystemExit("not all ids processed: %d/%d missing=%s" % (len(done), len(U), set(U)-done))

open(PATH, 'w', encoding='utf-8').write(''.join(out))
print("transformed", len(done), "events")
