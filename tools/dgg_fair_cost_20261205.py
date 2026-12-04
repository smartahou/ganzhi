# -*- coding: utf-8 -*-
"""DGG 公平描述成本 · 2026-12-05"""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "dgg_fair_cost_20261205.json")

bits = lambda n: math.log2(n)
selectors = {
    "longsheng_start_points": 5,
    "longsheng_stage_labels": 12,
    "offset_selectors": 4,
    "translation_offsets": 3,
    "wuhe_pairs": 5,
    "liuhe_axis": 1,
}
selector_bits = sum(bits(v) for v in selectors.values())
results = {}
for dom in (10, 12, 60):
    param_bits = selector_bits + 12 * bits(dom)
    results[f"furi_domain_{dom}"] = {
        "param_bits": round(param_bits, 3),
        "vs_28_distinct_days": {
            "bits": round(28 * bits(60), 3),
            "ratio": round(28 * bits(60) / param_bits, 2),
        },
        "vs_86_entries": {
            "bits": round(86 * bits(60), 3),
            "ratio": round(86 * bits(60) / param_bits, 2),
        },
    }

PAYLOAD = {
    "meta": {"date": "2026-12-05",
             "scope": "86项/42参数计数比不是比特压缩比；按参数域与复日映射域重算描述长度。"},
    "count_ratio": {"entries": 86, "params": 42, "ratio": round(86 / 42, 2),
                    "warning": "这是条目计数比，不是bits比。"},
    "selector_bits": round(selector_bits, 3),
    "selector_detail": selectors,
    "scenarios": results,
    "conclusions": [
        "2.05×只是86/42的计数比；按不同值28个计，参数模型约2.0–3.2×；按86条表项计，约6.1–9.8×；取决于复日映射域。",
        "复日映射是12项表，按log2(10/12/60)计差别显著，不能只算log2(12)。",
        "参数模型还需算子程序与共享表成本；直接表也可共享查表。公平比较必须固定编码。",
        "生成式描述可能更短，但压缩倍数不是固定2.05×；不推翻生成/语义/裁决三层分离。",
    ],
}
if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1)
    print(json.dumps(PAYLOAD, ensure_ascii=False, indent=1))
