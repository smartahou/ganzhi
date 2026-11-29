# -*- coding: utf-8 -*-
"""把仍为 range 的月/区间精度事件标记 window=True（month_window），并补注可能发生区间说明。"""
import re

PATH = 'tools/build_sample.py'
src = open(PATH, encoding='utf-8').read()

WINDOW_IDS = ['EVT-0009','EVT-0065','EVT-0067','EVT-0080','EVT-0082','EVT-0085','EVT-0199',
              'EVT-0166','EVT-0168','EVT-0171','EVT-0173','EVT-0179','EVT-0183','EVT-0184',
              'EVT-0185','EVT-0190','EVT-0192','EVT-0193','EVT-0196','EVT-0240','EVT-0243',
              'EVT-0247','EVT-0225','EVT-0198']

lines = src.splitlines(keepends=True)
out = []
i, n = 0, len(lines)
done = set()
while i < n:
    ln = lines[i]
    m = re.search(r'ev\(id="(EVT-\d+)"', ln)
    if m and m.group(1) in WINDOW_IDS and m.group(1) not in done:
        eid = m.group(1)
        blk = [ln]
        j = i
        while not lines[j].rstrip().endswith('),'):
            j += 1
            blk.append(lines[j])
        block = ''.join(blk)
        # 必须仍是 range
        if 'prec="range"' not in block:
            raise SystemExit("%s 已非 range，请检查" % eid)
        # 1) 插入 window=True（date clause 行的 cal="gregorian",）
        block2 = block.replace('cal="gregorian",', 'cal="gregorian", window=True,', 1)
        if block2 == block:
            raise SystemExit("未插入 window: %s" % eid)
        # 2) 补注
        if eid == 'EVT-0009':
            block3 = block2.replace(
                '月柱仅取区间起始日之节气月为锚，整区间不作唯一月柱断言。',
                '本记录为史料月份所指『可能发生日期范围』，非事件实际始终；不再据月朔推定日干支，跨节气月不强定月柱。')
            if block3 == block2:
                raise SystemExit("EVT-0009 注释未替换")
        else:
            block3 = block2.replace(
                '原为年精度。"',
                '原为年精度。此区间为史料月份所指『可能发生日期范围』，非事件实际始终；起点为月朔，不据以推定日干支，跨节气月不强定月柱。"')
            if block3 == block2:
                raise SystemExit("注释未替换: %s" % eid)
        out.append(block3)
        done.add(eid)
        i = j + 1
        continue
    out.append(ln)
    i += 1

if len(done) != len(WINDOW_IDS):
    raise SystemExit("未处理全: 缺 %s" % (set(WINDOW_IDS) - done))
open(PATH, 'w', encoding='utf-8').write(''.join(out))
print("marked", len(done), "month_window events")
