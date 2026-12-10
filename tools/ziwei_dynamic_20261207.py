# -*- coding: utf-8 -*-
"""紫微动态辅曜：独立复算 36/72/60（2026-12-07，r18）

固定子年顺行小限；72 命身对，每对两个相差 6 月/时的输入。
读三合（含同宫）的无名数量/左右身份，以及含对宫的数量。
"""
import itertools
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "ziwei_dynamic_20261207.json")
B = "子丑寅卯辰巳午未申酉戌亥"


def natal(m, h):
    return {"命": (2 + m - h) % 12, "身": (2 + m + h) % 12,
            "左辅": (4 + m) % 12, "右弼": (10 - m) % 12}


def in3(p, center):
    return p in {center, (center + 4) % 12, (center + 8) % 12}


def in_opp(p, center):
    return p in {center, (center + 4) % 12, (center + 8) % 12, (center + 6) % 12}


def main():
    # 72 命身对：选 m,h 与其 +6 代表；每个对只取一个起点
    pairs = {}
    for m, h in itertools.product(range(12), repeat=2):
        n = natal(m, h)
        key = (n["命"], n["身"])
        pairs.setdefault(key, (m, h))
    assert len(pairs) == 72
    start = B.index("戌")  # 子年顺行小限起点
    res = {"pairs": len(pairs), "split_unnamed": 0, "split_identity": 0, "split_opposite": 0}
    examples = []
    for key, (m, h) in pairs.items():
        a, b = natal(m, h), natal((m + 6) % 12, (h + 6) % 12)
        diff_u = diff_i = diff_o = False
        for r in range(12):
            L = (start + r) % 12
            ua = int(in3(a["左辅"], L)) + int(in3(a["右弼"], L))
            ub = int(in3(b["左辅"], L)) + int(in3(b["右弼"], L))
            ia = (in3(a["左辅"], L), in3(a["右弼"], L))
            ib = (in3(b["左辅"], L), in3(b["右弼"], L))
            oa = int(in_opp(a["左辅"], L)) + int(in_opp(a["右弼"], L))
            ob = int(in_opp(b["左辅"], L)) + int(in_opp(b["右弼"], L))
            diff_u |= ua != ub
            diff_i |= ia != ib
            diff_o |= oa != ob
        res["split_unnamed"] += diff_u
        res["split_identity"] += diff_i
        res["split_opposite"] += diff_o
        if len(examples) < 5 and (diff_u or diff_i or diff_o):
            examples.append({"命身": key, "m": m, "h": h,
                             "split_unnamed": diff_u, "split_identity": diff_i,
                             "split_opposite": diff_o})
    out = {"meta": {"date": "2026-12-07", "batch": "20261207_r18",
                    "scope": "紫微辅曜动态复算；固定子年顺行小限。",
                    "warning": "只读照临，不是现实断事。"},
           "result": res, "examples": examples,
           "checks": {"unnamed_36": res["split_unnamed"] == 36,
                      "identity_72": res["split_identity"] == 72,
                      "opposite_60": res["split_opposite"] == 60},
           "findings": [
               "72 命身对在 12 岁内，只问三合含同宫的无名辅曜数量，36 对分叉。",
               "问左右身份，72 对全分叉；身份比数量保留更多信息。",
               "含对宫后只问数量，60 对分叉；对宫增加了区分但非全部。",
               "因此“当前夹命 76 类”不自动保证未来动态夹命；动态输出要按具体读法重算。"
           ]}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(res)
    print(out["checks"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
