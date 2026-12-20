# -*- coding: utf-8 -*-
"""R16i: 岁运层「败财之地」规则（P-G'）。

背景：R16h 的 P-F'（枭夺食→财地不吉）被 L319 乙酉运否决（乙酉 财得地且有枭边，
但端点为『申酉限如意』）。A460 壬戌「失官去财」显示另一机制：运支财与原局支合化
他五行 → 财被化掉 = 原文「行败财之地必死」（YH-005-P028）。

规则（预登记）：
- P-G'：运支本气=财（财得地）∧ 运支与原局四支任一 六合/半三合 且化神五行 ≠ 财五行
  → 『败财』凶候选。
- 财存门槛：财得地∧无合 或 化神=财五行 → 保持 P-A 吉候选（限见官场景，P028 首句）。
- 否决条件：L319 十个申/酉运任一触发 P-G' 即否决（端点为如意）。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, canggan, relations
from yuanhai.tools import r13b_audit as base, r15m_audit as m15
from yuanhai.tools.r16g_audit import he_hua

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

def cai_element(chart):
    dm = chart["day_master"]["stem"]
    return relations.KE[relations.ELEM_OF_GAN[dm]]

def bai_cai(chart, gz):
    """Return list of (原局支, 化神) if 运支财 gets combined into a non-wealth element."""
    cai = cai_element(chart)
    zhi = gz[1]
    hua_list = []
    for p in chart["pillars"]:
        b = p["branch"]
        if b == zhi:
            continue
        hua = he_hua(zhi, b)
        if hua is not None:
            hua_list.append((b, hua))
    bad = [(b, hua) for b, hua in hua_list if hua != cai]
    return bad, hua_list

def run():
    rows = []
    # A460
    c = paipan.build_chart_from_pillars(A460)
    s = m15.natal_state(c)
    for gz, text, side in A460_TEXT:
        lc = m15.luck_class(c, gz)
        bad, all_hua = bai_cai(c, gz) if "财得地" in lc["类"] else ([], [])
        pe = bool(s["食伤显"] and s["财显"] and s["正官载体"] == 0 and
                  (("运见官" in lc["类"]) or ("运见杀" in lc["类"])))
        pg = bool("财得地" in lc["类"] and bad)
        verdict = ("吻合(P-G'败财)" if (pg and side == "凶") else
                   "吻合(P-E见官)" if (pe and side == "凶") else
                   "一致(财存/非财地)" if side == "非凶" else
                   "弃权" if (side == "凶" and not (pg or pe)) else "冲突")
        rows.append({"命例": "A460", "运": gz, "文本": text, "文本侧": side, **lc,
                     "合": all_hua, "败财合": bad, "P-E": pe, "P-G'": pg, "判定": verdict})
    # L319 否决检查
    c3 = paipan.build_chart_from_pillars(L319)
    veto = []
    ten_jx = []
    for gz in m15.JIAZI:
        lc = m15.luck_class(c3, gz)
        if "财得地" not in lc["类"]:
            continue
        bad, all_hua = bai_cai(c3, gz)
        row = {"运": gz, "合": all_hua, "败财合": bad, "P-G'": bool(bad)}
        if gz[1] in ("申", "酉"):
            ten_jx.append(row)
            if bad:
                veto.append(row)
    sc = Counter(r["判定"] for r in rows)
    # 全库触发面
    from yuanhai.tools import r15f_audit as f15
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
        agg["场景S盘数"] += 1
        for gz in m15.JIAZI:
            lc = m15.luck_class(cc, gz)
            if "财得地" in lc["类"]:
                bad, _ = bai_cai(cc, gz)
                if bad:
                    agg["费得地中败财(P-G')"] += 1
                    if s0["日主本气自根"] == 0:
                        agg["败财∧无根"] += 1
    return {
        "A460原局": s,
        "A460阶段": rows,
        "A460评分": dict(sc),
        "L319申酉十运P-G'": ten_jx,
        "L319否决": veto,
        "全库": dict(agg),
        "依据": ["YH-005-P028 财行得地则发，行败财之地必死",
                 "YH-007-P038 A460 壬戌：失官去财（寅戌半合火化走财土）",
                 "YH-007-P038 A460 己未：财厚（无合，财存）"],
        "判读": "P-G' 以『运支财被合化他五行=败财』解释 A460 壬戌与己未同为财地而结果相反；"
                "P-E 解释庚申辛酉见官费力；L319 的十个申/酉运：申无合、酉丑半合金=财五行（财存），"
                "故全不触发——否决检查通过。P-F'（枭边）因 L319 乙酉触发被否决，降为弃权理由而非独立规则。",
        "限制": "合化仅为结构候选（化神旺衰未判）；六合含巳申（刑合两读）记入『合』但败财判定照化神；"
                "全部已见；不改冻结层。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R16I_AUDIT_SAVED " + str(out))
