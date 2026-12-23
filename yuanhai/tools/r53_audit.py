"""R53 只用 R24 公开旧盘作合成对照。无需个人输入或现实标签。"""
from collections import Counter
from pathlib import Path
import json
import sys

from yuanhai.engine import calendar, dayun, transmission as m

DOCS = Path(__file__).resolve().parents[1] / "docs"
OUT = DOCS / "r53_results.json"


def scan(panels):
    counts = Counter()
    for p in panels:
        for forward in (True,False):
            period = dayun.dayun_sequence(p[1],forward,1)[0]
            seq = [m.board(p,period,gz) for gz in calendar.JIAZI]
            for a,b in zip(seq,seq[1:]+seq[:1]):
                counts["比较数"] += 1
                delta = tuple(j-i for i,j in zip(a[0],b[0]))
                actual = m.delta(m.totals(*b),m.totals(*a))
                same = a[1]==b[1]
                if same and actual!=m.totals(delta,a[1]):
                    raise AssertionError("同中继未相消")
                eq = actual==m.totals(delta,m.FULL)
                full = a[1]==b[1]==m.FULL
                if full and not eq:
                    raise AssertionError("全中继仍有偏离")
                counts["中继固定"] += int(same)
                counts["两端全开"] += int(full)
                counts["等于全开对照"] += int(eq)
                counts["两端未全开但相同结果"] += int(eq and not full)
                counts["前后五项逐法全平"] += int(not any(any(line) for line in actual))
    return dict(counts)


def run():
    data = json.loads((DOCS/"r24_results.json").read_bytes())["窗口"]
    panels = [tuple(x["四柱"]) for x in data]
    if len(set(panels))!=len(panels):
        raise ValueError("请去重")
    return {"范围":"固定 R24 旧盘，每盘取顺逆首运各一，六十年柱循环比较相邻两柱。"
                  "只测全部位置保留的表示。非实际运序、未计合冲退出、没有个人信息或结果标签。",
            "不同原局":len(panels),"结构对照":scan(panels)}


if __name__=="__main__":
    r = run()
    dest = Path(sys.argv[1]) if len(sys.argv)>1 else OUT
    dest.write_bytes((json.dumps(r,ensure_ascii=False,indent=1)+"\n").encode("utf8"))
    print(r)
