# -*- coding: utf-8 -*-
"""R16j: 败财之地紧口径 —— 化神引化要求。

宽口径（R16i）：运支财与原局支合化他五行即败财（全库 255/510 财地阶段，过宽）。
紧口径（本批预登记）：败财合还需化神得引——化神五行 = 月令本气五行 或 化神透干任一。
端点必须保持：
- A460 壬戌：寅戌化火，月令巳本气丙火 → 得引 → 仍败财凶。
- L319 申/酉：酉丑化金=财五行（不属败财）→ 不受影响。
- A460 己未：无合 → 不受影响。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, canggan, relations
from yuanhai.tools import r13b_audit as base, r15f_audit as f15, r15m_audit as m15
from yuanhai.tools.r16i_audit import bai_cai
from yuanhai.tools.r15o_audit import SANHE, LIUCHONG  # noqa: F401  (vocab reuse)

def yin_hua(chart, elem):
    """化神得引：月令本气五行=化神 或 四柱干透化神五行。返回证据列表。"""
    evid = []
    month = chart["pillars"][1]["branch"]
    mq = [h for h in canggan.hidden_of(month) if h["qi"] == "本气"][0]["stem"]
    if relations.ELEM_OF_GAN[mq] == elem:
        evid.append("月令本气%s（%s）" % (elem, mq))
    for p in chart["pillars"]:
        if relations.ELEM_OF_GAN[p["stem"]] == elem:
            evid.append("透干%s" % p["stem"])
    return evid

def run():
    # 端点回归
    c_a = paipan.build_chart_from_pillars(["戊子", "丁巳", "甲辰", "丙寅"])
    bad, _ = bai_cai(c_a, "壬戌")
    a460 = {"壬戌败财合": bad, "引化": yin_hua(c_a, bad[0][1]) if bad else [],
            "紧口径仍凶": bool(bad and yin_hua(c_a, bad[0][1]))}
    c_l = paipan.build_chart_from_pillars(["乙亥", "己丑", "丁亥", "庚戌"])
    l319 = {}
    for gz in m15.JIAZI:
        lc = m15.luck_class(c_l, gz)
        if "财得地" in lc["类"] and gz[1] in ("申", "酉"):
            bad2, _ = bai_cai(c_l, gz)
            l319[gz] = {"败财合": bad2, "紧口径触发": bool(bad2 and yin_hua(c_l, bad2[0][1]))}
    l319_ok = not any(v["紧口径触发"] for v in l319.values())
    # 全库对比
    known = set(f15.ab.known())
    for path in (f15.ab.PATH, f15.ag.PATH):
        known |= {tuple(x["pillars"]) for x in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    known = {tuple(p) for p in known if f15.calendar_consistent(p)}
    agg = Counter()
    for p in sorted(known):
        try:
            cc = paipan.build_chart_from_pillars(list(p))
        except Exception:
            continue
        s0 = m15.natal_state(cc)
        if not s0["场景S"]:
            continue
        for gz in m15.JIAZI:
            lc = m15.luck_class(cc, gz)
            if "财得地" in lc["类"]:
                agg["财地阶段"] += 1
                bad3, _ = bai_cai(cc, gz)
                if bad3:
                    agg["宽口径败财"] += 1
                    if yin_hua(cc, bad3[0][1]):
                        agg["紧口径败财(引化)"] += 1
    return {
        "A460壬戌": a460,
        "L319申酉": {"明细": {str(k): v for k, v in l319.items()}, "否决检查通过": l319_ok},
        "全库": dict(agg),
        "判读": "紧口径把『合化即败财』收紧为『化神得月令或透干引化』。若 A460 壬戌（月令巳火引化）仍凶、"
                "L319 否决检查仍通过，而全库犯率显著下降（预期 255→数十），则败财规则获得可用的特异度。",
        "限制": "引化只认月令本气与四柱透干（不含大运干、司令分野、化神旺衰）；结构候选口径；全部已见。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R16J_AUDIT_SAVED " + str(out))
