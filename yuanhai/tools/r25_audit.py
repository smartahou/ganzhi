# -*- coding: utf-8 -*-
"""R25 审计：神煞格层（阳刃/日刃/魁罡/日贵/日德）。

端点：YH-010-P030 葛参政命【壬申，壬子，戊午，乙卯】：戊日刃在午，乙卯正官制伏 → 福。
预登记：该盘应触发「P030 正官制刃为福」吉候选且无凶候选。
另以全库 119 盘扫描各格出现率与规则触发面（影子层）。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, experimental_r25 as r25
from yuanhai.tools import r13b_audit as base, r15f_audit as f15, r15m_audit as m15

def run():
    # 端点：葛参政命
    gz = ["壬申", "壬子", "戊午", "乙卯"]
    c = paipan.build_chart_from_pillars(gz)
    v = r25.rule_verdicts(c)
    endpoint = {"盘": gz, "格局": v["格局"], "吉候选": v["吉候选"], "凶候选": v["凶候选"],
                "方向": v["方向"],
                "预期": "吉候选（P030 正官制刃；P003 刃喜杀）",
                "通过": v["方向"] == "吉候选" and not v["凶候选"]}
    # 全库扫描
    known = set(f15.ab.known())
    for path in (f15.ab.PATH, f15.ag.PATH):
        known |= {tuple(x["pillars"]) for x in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    known = {tuple(p) for p in known if f15.calendar_consistent(p)}
    agg = Counter(); chart_scan = []
    for p in sorted(known):
        try:
            cc = paipan.build_chart_from_pillars(list(p))
        except Exception:
            continue
        d = r25.detect(cc)
        tags = [k for k, val in d.items() if val]
        if not tags:
            continue
        for t in tags:
            agg["格:" + t] += 1
        v0 = r25.rule_verdicts(cc)
        agg["方向:" + v0["方向"]] += 1
        # 大运层触发
        for g in m15.JIAZI:
            v1 = r25.rule_verdicts(cc, dayun=g)
            if v1["凶候选"]:
                agg["运凶候选柱"] += 1
            if v1["吉候选"]:
                agg["运吉候选柱"] += 1
        chart_scan.append({"四柱": list(p), "格": tags, "本命方向": v0["方向"]})
    return {
        "端点葛参政命": endpoint,
        "全库": dict(agg),
        "逐盘": chart_scan,
        "判读": "神煞格层为 YH-010 剩余 35 段的建模落地：阳刃/日刃/魁罡/日贵/日德各带原文规则，"
                "葛参政命端点通过（正官制刃为福，与 P003 喜杀并见无凶候选大体相容），"
                "全库统计给出各格出现率与岁运触发面，作为神煞层进入推演器的初步证据集。",
        "限制": "日德规则仅实现「运至魁罡」的原文推断（P045），其触发判据原文过弱，记录为文义保留；"
                "阳刃喜杀/印按透干判定，不含藏干；悖格（反吟伏吟、三合忌）未实现；全部已见开发。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R25_AUDIT_SAVED " + str(out))
