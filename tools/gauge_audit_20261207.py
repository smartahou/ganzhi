# -*- coding: utf-8 -*-
"""规范审计：同结构、不同规范/估值的最小证据（2026-12-07，r15）

不是统计实验；是把“结构不能唯一决定判断”写成可复核的案例表。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "gauge_audit_20261207.json")

CASES = [
    {
        "id": "JC-P6",
        "system": "建除",
        "structure": "月建与日支的相位差 = 6（破位）",
        "gauge": "月建起例/文本传统",
        "valuation_A": "秦除：破——不可为、不利",
        "valuation_B": "丛辰：外阴——利祭祀、作事",
        "same_orbit_diff_valuation": True,
        "note": "同名相位，不同宜忌；结构相同，估值不同。"
    },
    {
        "id": "JC-P9",
        "system": "建除",
        "structure": "相位差 = 9（收位）",
        "gauge": "月建起例/文本传统",
        "valuation_A": "秦除：收——入、纳财",
        "valuation_B": "丛辰：秀——不宜出行",
        "same_orbit_diff_valuation": True,
        "note": "同一相位，事项方向不同。"
    },
    {
        "id": "LR-HX09AB",
        "system": "六爻",
        "structure": "渐之剥，辰月丙申日，同一本变卦与动爻",
        "gauge": "所问对象/用神选择",
        "valuation_A": "妻财（行人）：申日应",
        "valuation_B": "父母（书信）：空+回头克，未得",
        "same_orbit_diff_valuation": True,
        "note": "同盘两事件；用神/对象是局部选择，不是结构函数。"
    },
    {
        "id": "ZP-PAIR",
        "system": "子平",
        "structure": "八字字符多重集相同、日柱与月支相同（丁/戊先后不同）",
        "gauge": "柱位/透干/月令取用",
        "valuation_A": "丁在戊前：官透所在柱不同",
        "valuation_B": "戊在丁前：同一字符集，位置不同",
        "same_orbit_diff_valuation": True,
        "note": "只用字符计数/固定日柱无法区分；位置是规范信息。"
    },
    {
        "id": "NY-FORM",
        "system": "纳音",
        "structure": "六十甲子环",
        "gauge": "生成公式/律数",
        "valuation_A": "大衍：49−合数→五行→所生",
        "valuation_B": "增量：[1,1,2] 对序→五行",
        "same_orbit_diff_valuation": False,
        "note": "输出 60/60 相同，机制不同；这是输出等价、生成不可辨识，不是估值不同。"
    },
    {
        "id": "LR-C1C5",
        "system": "六壬",
        "structure": "同课/同盘（集应钤卷九 C1–C5）",
        "gauge": "所问事项/类神",
        "valuation_A": "讼：官鬼/朱雀",
        "valuation_B": "宅/行止：父母/青龙等",
        "same_orbit_diff_valuation": True,
        "note": "同课异对象；类神随事项切换。"
    }
]


def main():
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r15",
                 "scope": "规范审计的最小案例表；不是统计验证。",
                 "warning": "same_orbit_diff_valuation=True 只证明结构不唯一决定判断；不证明判断有效。"},
        "cases": CASES,
        "summary": {
            "n": len(CASES),
            "diff_valuation": sum(1 for c in CASES if c["same_orbit_diff_valuation"]),
            "output_equivalent_mechanism_diff": sum(1 for c in CASES if c["id"] == "NY-FORM")
        },
        "no_go": "若 x,x' 有相同 G-不变量（同轨道）但 V(x)≠V(x')，则任何只依赖 G-不变量的函数都无法预测 V。",
        "findings": [
            "建除同相位不同宜忌：结构相同、估值不同。",
            "六爻同盘不同对象：用神/类神是局部选择，不是结构函数。",
            "子平同字符集不同柱位：位置/透干是额外规范信息。",
            "纳音两公式输出等价但机制不同：输出不能辨识生成。",
            "六壬同课异对象：类神随事项切换，单一全局取用不存在。",
            "因此“从结构推出判断”在规范依赖处必失败；需要额外规范/对象/文本信息。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("n", out["summary"]["n"], "diff", out["summary"]["diff_valuation"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
