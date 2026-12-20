# -*- coding: utf-8 -*-
"""R15n: P-B 脱气凶 的条件精化（G 系交叉）。

R15m 发现 P-B（日主无本气自根）过宽：场景 S 盘中 280/510 财得地阶段同时是 P-B
候选，等于「大半财运=死候选」。本批以冻结强度系（r14 G11：负向储备口径）替换
操作化条件：
- P-B'（精化）：场景 S ∧ 财得地 ∧ G11=弱 → 凶/脱气候选。
锚点：
- L319（乙亥己丑丁亥庚戌）：G11=弱，申/酉 须全部触发 P-B'。
- A460（戊子丁巳甲辰丙寅）：G11=旺，财地（戊午己未）不得触发 P-B'（文本「财厚」非凶）。
产出：过宽对比（P-B vs P-B'）、LIKE 率、端点上界。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, experimental_r14 as r14
from yuanhai.tools import r13b_audit as base, r13f_audit as f13f, r15m_audit as m15

def strength_weak(chart):
    c, g, pr, w = f13f.predict(list(chart))
    vals = {}
    for m in ("H11", "H13"):
        match = r14.strength(c, g, w[m])
        gr = r14.grounded_strength(c, g, w[m], match)
        vals[m] = gr["模型"]["G11"]
    return vals

def run():
    # 端点 1: L319
    p1 = ["乙亥", "己丑", "丁亥", "庚戌"]
    c1 = paipan.build_chart_from_pillars(p1)
    s1 = m15.natal_state(c1)
    g11_1 = strength_weak(p1)
    ev1 = m15.eval_chart(c1, m15.JIAZI)
    rows1 = []
    for r in ev1["阶段"]:
        pb2 = r["P-A(财得地吉)"] and "弱" in (g11_1["H11"], g11_1["H13"])
        rows1.append({**r, "P-B'(G弱脱气)": pb2})
    jx1 = [r for r in rows1 if r["运"][1] in ("申", "酉")]
    # 端点 2: A460 控制（G旺，财地不触发）
    p2 = ["戊子", "丁巳", "甲辰", "丙寅"]
    c2 = paipan.build_chart_from_pillars(p2)
    g11_2 = strength_weak(p2)
    ev2 = m15.eval_chart(c2, m15.JIAZI)
    cai2 = [r for r in ev2["阶段"] if "财得地" in r["类"]]
    pb2_hits = [r["运"] for r in cai2 if "弱" in (g11_2["H11"], g11_2["H13"])]
    # 全库
    from yuanhai.tools import r15f_audit as f15
    known = set(f15.ab.known())
    for path in (f15.ab.PATH, f15.ag.PATH):
        known |= {tuple(x["pillars"]) for x in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    known = {tuple(p) for p in known if f15.calendar_consistent(p)}
    agg = Counter(); weak_charts = 0; s_charts = 0; s_weak = 0
    for p in sorted(known):
        try:
            cc = paipan.build_chart_from_pillars(list(p))
        except Exception:
            continue
        s = m15.natal_state(cc)
        if not s["场景S"]:
            continue
        s_charts += 1
        g = strength_weak(p)
        weak = "弱" in (g["H11"], g["H13"])
        s_weak += weak
        for gz in m15.JIAZI:
            lc = m15.luck_class(cc, gz)
            if "财得地" in lc["类"]:
                agg["财得地"] += 1
                if s["日主本气自根"] == 0:
                    agg["P-B旧(无根)"] += 1
                if weak:
                    agg["P-B'(G弱)"] += 1
    return {
        "L319": {"原局S": s1["场景S"], "G11": g11_1,
                 "申酉P-A": all(r["P-A(财得地吉)"] for r in jx1),
                 "申酉P-B'(G弱)": all(r["P-B'(G弱脱气)"] for r in jx1),
                 "申酉P-B旧(无根)": all(r["P-B(脱气凶)"] for r in jx1)},
        "A460控制": {"G11": g11_2, "财得地运数": len(cai2),
                     "其中P-B'触发": pb2_hits,
                     "预期": "G旺→P-B'不得触发"},
        "全库": {"场景S盘数": s_charts, "其中G弱盘数": s_weak,
                 "财得地阶段": agg["财得地"],
                 "P-B旧过宽数": agg["P-B旧(无根)"], "P-B'精化数": agg["P-B'(G弱)"]},
        "依据": ["YH-005-P029 L319 入金脱气遂死（G11弱实证）",
                 "『伤官之格、财旺身弱……岁运又见必死』：财旺+身弱双条件",
                 "R14d G11=负向储备口径（冻结开发模型，单一近身本气根不等于身旺）"],
        "判读": "以冻结 G11 替换『无本气自根』为身弱见证后，P-B' 在 L319 端点上全数触发、"
                "在 G 旺控制盘（A460 财厚语境的甲日 14 财地运）上零触发；全库过宽率应显著下降。"
                "若 P-B' 仍接近 P-B 的覆盖率，说明 G11 在本场景不具区分力，则否定该精化并回到条件悬置。",
        "限制": "G11 为开发后冻结模型（非同源独立）；H11/H13 两世界 G11 一致才计弱（不一致按『不弱』保守）；"
                "P-B' 仍是方向候选，不判现实生死；不改冻结层。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R15N_AUDIT_SAVED " + str(out))
