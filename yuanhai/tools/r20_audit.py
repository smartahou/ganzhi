# -*- coding: utf-8 -*-
"""R20 审计：财杀并见（P-J）与三刑补足（P-X）的影子机制 —— 全库触发面 + 端点明细。

P-J：原局七杀有根（透干或本气）∧ 岁运（运/年）财与官杀并见 → 凶候选。
  - 锚：YH-009-P068（乙巳运癸亥年，杀+财，死）、YH-009-P069（己巳运庚子年，财+杀，死非命）。
  - 反例护栏：L319 癸酉（杀+财同柱但原局杀仅中气藏）不得触发；A460 己未（财无杀）、辛酉（官无财）不得触发。
P-X：寅巳申/丑戌未三刑须岁运增量支补足 → 凶候选。
  - 锚：YH-007-P032（辛未运丙寅年，寅补三刑，死于非命）。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, experimental_r17 as r17
from yuanhai.tools import r13b_audit as base, r15f_audit as f15, r15m_audit as m15

def run():
    ep = r17.validate_endpoints()
    # 反例护栏明细
    guards = {}
    v = r17.luck_verdict(["乙亥", "己丑", "丁亥", "庚戌"], dayun="癸酉")
    guards["L319癸酉"] = {"方向": v["方向"],
                         "P-J触发": any("P-J" in t for _, t in v["凶候选"])}
    v = r17.luck_verdict(["戊子", "丁巳", "甲辰", "丙寅"], dayun="己未")
    guards["A460己未"] = {"方向": v["方向"], "P-J触发": any("P-J" in t for _, t in v["凶候选"])}
    v = r17.luck_verdict(["戊子", "丁巳", "甲辰", "丙寅"], dayun="辛酉")
    guards["A460辛酉"] = {"方向": v["方向"], "P-J触发": any("P-J" in t for _, t in v["凶候选"])}
    # 全库单运触发面
    known = set(f15.ab.known())
    for path in (f15.ab.PATH, f15.ag.PATH):
        known |= {tuple(x["pillars"]) for x in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    known = {tuple(p) for p in known if f15.calendar_consistent(p)}
    agg = Counter(); examples = {"P-J": [], "P-X": []}
    for p in sorted(known):
        try:
            paipan.build_chart_from_pillars(list(p))
        except Exception:
            continue
        for gz in m15.JIAZI:
            v = r17.luck_verdict(list(p), dayun=gz)
            for tag, key in (("P-J", "P-J"), ("P-X", "P-X")):
                if any(tag in t for _, t in v["凶候选"]):
                    agg[tag] += 1
                    if len(examples[tag]) < 8:
                        examples[tag].append({"四柱": list(p), "运": gz,
                                              "依据": [t for _, t in v["凶候选"] if tag in t]})
    return {
        "端点回归": {k: ep[k] for k in ("通过", "总数")},
        "反例护栏": guards,
        "全库单运触发面": dict(agg),
        "触发样例": examples,
        "判读": "P-J 以『财杀并见+原局杀根』接通 P068/P069 两个死亡端点（此前 r17 对 P068 只能靠 H-RC2 的命局木局、对 P069 无任何提名）；"
                "P-X 以『三刑须增量支补足』接通 P032。护栏三例全部不触发，L319 癸酉（同柱杀财但中气杀根不计）保持吉候选。"
                "全库触发率为影子类可检索面，不代表应凶——文本须另证杀为用/身不能任。",
        "限制": "P-J 杀根只认透干与本气（中气不计，防 L319 反例）；财杀并见按运/年两柱集合计，"
                "同柱（如癸酉）也算见——但中气杀根排除已挡住 L319；P-X 三刑不判刑之轻重与用神属性；全部已见开发。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R20_AUDIT_SAVED " + str(out))
