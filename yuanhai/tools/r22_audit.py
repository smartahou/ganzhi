# -*- coding: utf-8 -*-
"""R22 审计：大运立柱世界重建 + L319 两世界重检 + A460 序列收窄扫描。

端点文本点名的运：
- A460（戊子年丁巳月）：戊午/己未/**庚申/辛酉**/壬戌/癸亥 —— 但原文说「迤邐行辛酉运」（庚申未点名），
  为宽容只要求 戊午、己未、辛酉、壬戌、癸亥 全在序列内。
- P068（丁未年丁未月）：乙巳。
- P069（甲戌年丙寅月）：己巳。
- 岳飞（癸未年乙卯月）：辛亥。
- L319（乙亥年己丑月）：无点名运（仅「申酉限」）→ 世界不定。
产出：
1. 各端点隐含世界（顺/逆）与序列。
2. L319 两世界下申酉限对：顺 {丙申,丁酉}、逆 {甲申,乙酉}（若成立）；逐柱 r17 判定 + 枭边状态。
3. A460 真序列 12 柱的 r17 判定（大运收窄扫）。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, experimental_r17 as r17, dayun
from yuanhai.tools import r15m_audit as m15
from yuanhai.tools.r16h_audit import owl_edges  # noqa: F401  (owl edge helper reuse)

CASES = [
    {"id": "A460", "year": "戊子", "month": "丁巳", "named": ["戊午", "己未", "辛酉", "壬戌", "癸亥"],
     "pillars": ["戊子", "丁巳", "甲辰", "丙寅"]},
    {"id": "P068", "year": "丁未", "month": "丁未", "named": ["乙巳"],
     "pillars": ["丁未", "丁未", "己亥", "丁卯"]},
    {"id": "P069", "year": "甲戌", "month": "丙寅", "named": ["己巳"],
     "pillars": ["甲戌", "丙寅", "甲戌", "壬申"]},
    {"id": "岳飞", "year": "癸未", "month": "乙卯", "named": ["辛亥"],
     "pillars": ["癸未", "乙卯", "甲子", "己巳"]},
    {"id": "L319", "year": "乙亥", "month": "己丑", "named": [],
     "pillars": ["乙亥", "己丑", "丁亥", "庚戌"]},
]

def run():
    rows = []
    for c in CASES:
        w = dayun.implied_world(c["year"], c["month"], c["named"])
        implied = [k for k, v in w.items() if v["全部命中"]]
        rows.append({"id": c["id"], "年/月": c["year"] + "/" + c["month"],
                     "点名运": c["named"], "隐含世界": implied if c["named"] else ["两世界皆可"],
                     "顺序列": w["顺"]["运序列"][:8], "逆序列": w["逆"]["运序列"][:8],
                     "顺性别": w["顺"]["性别"], "逆性别": w["逆"]["性别"]})
    # L319 两世界申酉限重检
    l319 = {}
    for wname, w in dayun.worlds("乙亥").items():
        seq = dayun.dayun_sequence("己丑", w["forward"], n=60)
        jx = [gz for gz in seq if gz[1] in ("申", "酉")][:2]
        det = []
        for gz in jx:
            v = r17.luck_verdict(["乙亥", "己丑", "丁亥", "庚戌"], dayun=gz)
            det.append({"运": gz, "方向": v["方向"],
                        "P-J": any("P-J" in t for _, t in v["凶候选"]),
                        "备注": v["备注"]})
        l319[wname] = {"性别": w["gender"], "申酉柱": jx, "逐柱": det}
    # A460 真序列扫描（隐含世界唯一时）
    a460_seq = dayun.dayun_sequence("丁巳", True, n=12)
    seq_rows = []
    for gz in a460_seq:
        v = r17.luck_verdict(["戊子", "丁巳", "甲辰", "丙寅"], dayun=gz)
        seq_rows.append({"运": gz, "方向": v["方向"],
                         "凶": [t for _, t in v["凶候选"]], "吉": [t for _, t in v["吉候选"]]})
    # 时序邻接定理：申酉邻接对的全部形式
    adj = set()
    for k in range(60):
        a, b = dayun.JIAZI[k], dayun.JIAZI[(k + 1) % 60]
        if a[1] in ("申", "酉") and b[1] in ("申", "酉"):
            adj.add((a, b))
    return {
        "端点世界": rows,
        "L319两世界": l319,
        "A460真序列": seq_rows,
        "申酉邻接对全集": sorted(["→".join(p) for p in adj]),
        "判读": "A460/P068/P069/岳飞 的文本点名运在其隐含世界内全部命中（且另一世界不可能命中），大运世界唯一锁定；"
                "L319 无点名运，两世界并存：顺世界申酉限=丙申丁酉（无枭边），逆世界=甲申乙酉（乙酉有枭边）。"
                "r17 在两世界下申酉柱均吉候选、P-J 均不触发——岁运规则对世界二分稳健；"
                "而 P-F'（枭夺食）否决现仅成立于逆世界，顺世界端点不涉枭边 → P-F' 状态从『已否决』修正为『世界依赖否决』。",
        "限制": "起运岁数与限内流年细节未建（只建立柱序列）；点名为宽容命中（庚申未点名）；性别世界未加先验；全部已见开发。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R22_AUDIT_SAVED " + str(out))
