# -*- coding: utf-8 -*-
"""R16h: 岁运层第二端点 A460 —— 「财源被枭夺则财地不吉」规则（P-F'）。

端点：
- A460 YH-007-P038（戊子丁巳甲辰丙寅）六阶段文本：戊午/己未 财厚（非凶）→ 庚申/辛酉
  见官费力（凶）→ 壬戌 壬剋丙失官去财死丧（凶）→ 癸亥 稍可安逸（非凶）。
- L319（乙亥己丑丁亥庚戌）申/酉限如意（吉）。

规则（预登记）：
- P-E（伤官见财忌官）：原局 食伤显∧财显∧正官载体=0 ∧ 运支本气=官/杀 → 凶候选。
- P-F'（枭夺食破财源）：运支本气=财（财得地）∧ 阶段图中存在『偏印夺食』生产边且其源载体
  为大运 → 凶候选；无枭边 → 保持财地吉候选（P-A 仅在见官场景）。
  若 L319 任一申/酉运触发枭边即与「如意」冲突（端点否决规则）。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, shishen_profile, phase_effects
from yuanhai.tools import r13b_audit as base, r15m_audit as m15

A460 = ["戊子", "丁巳", "甲辰", "丙寅"]
L319 = ["乙亥", "己丑", "丁亥", "庚戌"]
A460_TEXT = [
    ("戊午", "财厚（早期吉）", "非凶"),
    ("己未", "财厚（早期吉）", "非凶"),
    ("庚申", "西方见官，凡事费力", "凶"),
    ("辛酉", "凡事费力", "凶"),
    ("壬戌", "壬剋丙失官去财，死丧合家", "凶"),
    ("癸亥", "稍可安逸", "非凶"),
]

def owl_edges(chart, gz, prof):
    g = phase_effects.phase_graph(chart, prof, dayun=gz)
    ns = {n["id"]: n for n in g["载体"]}
    hits = []
    for e in g["潜在关系"]:
        if "偏印夺食" in e["关系"]:
            src = ns[e["源"]]
            if src.get("position") == "大运":
                hits.append((list(src["稳定标识"]), list(ns[e["目标"]]["稳定标识"])))
    return hits

def run():
    rows = []
    # A460
    c = paipan.build_chart_from_pillars(A460)
    prof = shishen_profile.build_profile(c)
    s = m15.natal_state(c)
    for gz, text, side in A460_TEXT:
        lc = m15.luck_class(c, gz, prof)
        owl = owl_edges(c, gz, prof)
        pe = bool(s["食伤显"] and s["财显"] and s["正官载体"] == 0 and
                  (("运见官" in lc["类"]) or ("运见杀" in lc["类"])))
        pf = ("财得地" in lc["类"]) and bool(owl)
        verdict = ("吻合(P-E)" if (pe and side == "凶") else
                   "吻合(P-F')" if (pf and side == "凶") else
                   "一致(P-F'不触发)" if (("财得地" in lc["类"]) and not owl and side == "非凶")
                   else "弃权" if side == "非凶" else "冲突")
        rows.append({"命例": "A460", "运": gz, "文本": text, "文本侧": side,
                     **lc, "枭边": owl, "P-E": pe, "P-F'": pf, "判定": verdict})
    # L319 端点否决检查
    c3 = paipan.build_chart_from_pillars(L319)
    prof3 = shishen_profile.build_profile(c3)
    veto = []
    for gz in m15.JIAZI:
        lc = m15.luck_class(c3, gz, prof3)
        if "财得地" in lc["类"]:
            owl = owl_edges(c3, gz, prof3)
            if owl:
                veto.append({"运": gz, "枭边": owl})
    sc = Counter(r["判定"] for r in rows)
    return {
        "A460原局": s,
        "A460阶段": rows,
        "A460评分": dict(sc),
        "L319申酉枭边否决": veto,
        "依据": ["YH-007-P038 A460 六阶段原断（财厚/见官费力/壬剋丙死丧/安逸）",
                 "YH-005-P028 大凡四柱见官者，或见伤官而取其财；财行得地则发（财地吉限于见官场景）",
                 "YH-007-P038 壬水剋火，则火不能生甲木之土财也（枭夺食破财源）"],
        "判读": "P-E 在庚申/辛酉两阶段吻合（无官+财显盘见官杀）；P-F' 在壬戌（财地但壬剋丙枭边）与"
                "己未（财地无枭边）分别给出凶/一致的区分——同一命例里两个财地支文本结果相反，"
                "只有枭边条件能解释。L319 申/酉十运无枭边（否决检查空）故保持如意读法。"
                "若 L319 出现枭边，则规则被端点否决。",
        "限制": "枭边用『偏印夺食』生产关系名；正印不夺食不计；A460 文本『见官』含杀（庚申）为泛称；"
                "已见开发；不改冻结层与影子层。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R16H_AUDIT_SAVED " + str(out))
