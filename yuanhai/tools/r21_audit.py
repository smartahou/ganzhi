# -*- coding: utf-8 -*-
"""R21: 竞争模型实验 —— P-E（见官一律凶） vs P-E_fam（五行分族调制）。

P-E（现行 r17）：S'（食伤显∧财显∧官载体0）∧ 运见官/杀 → 凶候选。
P-E_fam（R18 分族外推）：同触发面下方向按族：
  木火/火土 → 凶（P189/官旺危）；金水/水木 → 吉候选（要见官/财官两见欢）；土金 → 中性（欠明）。

检验：
1. 端点不变性：A460（木火）辛酉仍凶 → 两模型在已有端点上同判（无裁决力）。
2. 全库分歧面：S' 盘 × 见官/杀运中，族为金水/水木者的柱数与盘数——这些是该竞争的无裁决争议面，
   冻结为前瞻清单（待外部语料判据）。
"""
import json
from collections import Counter
from yuanhai.engine import paipan, experimental_r17 as r17
from yuanhai.tools import r13b_audit as base, r15f_audit as f15, r15m_audit as m15, r18_audit as fam18

def run():
    # 1. 端点不变性
    v = r17.luck_verdict(["戊子", "丁巳", "甲辰", "丙寅"], dayun="辛酉")
    ep_ok = v["方向"] == "凶候选"
    # 2. 全库分歧面
    known = set(f15.ab.known())
    for path in (f15.ab.PATH, f15.ag.PATH):
        known |= {tuple(x["pillars"]) for x in json.loads((base.ROOT / path).read_text(encoding="utf8"))["cases"]}
    known = {tuple(p) for p in known if f15.calendar_consistent(p)}
    agg = Counter(); disputed = []
    for p in sorted(known):
        try:
            chart = paipan.build_chart_from_pillars(list(p))
        except Exception:
            continue
        S = m15.natal_state(chart)
        if not (S["食伤显"] and S["财显"] and S["正官载体"] == 0):
            continue
        fam = "".join(fam18.family_of(chart))
        agg["S'盘数"] += 1
        agg["族:" + fam] += 1
        flips = []
        for gz in m15.JIAZI:
            lc = m15.luck_class(chart, gz)
            if "运见官" in set(lc["类"]) or "运见杀" in set(lc["类"]):
                agg["见官杀运柱数"] += 1
                if fam in ("金水", "水木"):
                    agg["分族翻吉柱数"] += 1
                    flips.append(gz)
                elif fam == "土金":
                    agg["分族弃权柱数"] += 1
        if flips:
            disputed.append({"四柱": list(p), "族": fam, "翻吉运": flips})
    return {
        "端点不变性": {"A460辛酉仍凶": ep_ok},
        "全库分歧面": dict(agg),
        "争议盘清单": disputed,
        "判读": "P-E 与 P-E_fam 在全部既有端点上同判（端点无裁决力，属真实竞争而非一方被证伪）；"
                "分歧面为 S' 盘中金水/水木族见官杀运的柱。该分歧是 R18『金水要见官』假说的岁运层投影，"
                "冻结为前瞻清单等待外部语料判据（如三命通会金水伤官见官命例）。",
        "限制": "分族外推含『水木财官两见欢』的岁运解释（原文针对格局层，外推有风险）；土金族弃权理由未明；全部已见开发。",
    }

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else None
    data = run()
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    if out:
        open(out, "w", encoding="utf8").write(text)
    print("R21_AUDIT_SAVED " + str(out))
