# -*- coding: utf-8 -*-
"""R9a diagnostic benchmark: explicit classical strength labels, development only.

Do not fit thresholds or call these historical textual judgments ground truth
about real lives. C-YH-020/022 are duplicate charts, not extra observations.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine import paipan, relations, changsheng, body_nature

# Literal anchors in the curated case records; non-weak is not equivalent to strong.
# C012 is specifically 身弱于亥; C018 is relative to pressure.
LABELS = {
    "C-YH-004": ("非弱", "身不弱", "非弱不等于旺"),
    "C-YH-007": ("弱", "日弱", "日主"),
    "C-YH-009": ("旺", "此命身旺", "日主"),
    "C-YH-010": ("弱", "此命身弱", "日主"),
    "C-YH-011": ("旺", "此命身旺", "日主"),
    "C-YH-012": ("弱", "身弱于亥", "日坐及木局语境；整体标签待辨"),
    "C-YH-013": ("旺", "身与食神俱旺", "受损前的身食原文评价"),
    "C-YH-018": ("弱", "身弱难敌", "相对制克压力"),
    "C-YH-021": ("弱", "兼身又弱", "日主"),
}
DUPLICATES = {"C-YH-020": "C-YH-009", "C-YH-022": "C-YH-012"}


def inspect(chart):
    dm = chart["day_master"]["element"]
    stem = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    roots = [{"柱": p["position"], "支": p["branch"], "干": h["stem"], "气位": h["qi"]}
             for p in pillars for h in p["hidden"] if h["element"] == dm]
    month_relation = relations.relation(pillars[1]["branch_element"], dm)
    ratio, band = body_nature._strength(chart)
    return {"生扶比例": ratio, "计数基线": {"偏弱": "弱", "偏旺": "旺", "中和": "中"}[band],
            "月支对日主": month_relation,
            "月支基线": "旺" if month_relation in ("同", "生") else "弱",
            "全藏根": roots, "全藏根基线": "旺" if roots else "弱",
            "本气根基线": "旺" if any(r["气位"] == "本气" for r in roots) else "弱",
            "月支长生": changsheng.stage(stem, pillars[1]["branch"])[0],
            "日支长生": changsheng.stage(stem, pillars[2]["branch"])[0]}


def run():
    cases = {c["id"]: c for c in json.loads((ROOT / "kb/cases/cases.json").read_text(encoding="utf-8"))["cases"]}
    for duplicate, primary in DUPLICATES.items():
        assert cases[duplicate]["pillars"] == cases[primary]["pillars"]
    seen, rows = set(), []
    for cid, (label, quote, scope) in LABELS.items():
        c = cases[cid]
        assert quote in c["stated_judgment"], (cid, quote)
        key = tuple(c["pillars"])
        assert None not in key and key not in seen
        seen.add(key)
        row = inspect(paipan.build_chart_from_pillars(list(key)))
        rows.append({"id": cid, "四柱": list(key), "篇目": c["source_passage"],
                     "标签": label, "原文锚点": quote, "范围": scope, **row})
    models = ("计数基线", "月支基线", "全藏根基线", "本气根基线")
    strict = [r for r in rows if r["标签"] in ("旺", "弱")]
    scores = {m: {"一致": sum(r[m] == r["标签"] for r in strict),
                  "相反": sum(r[m] != r["标签"] and r[m] in ("旺", "弱") for r in strict),
                  "中间态": sum(r[m] == "中" for r in strict), "总数": len(strict)}
              for m in models}
    return {"性质": "已知开发命例诊断；非盲测或现实效度", "去重": DUPLICATES,
            "命例": rows, "旺弱八例比较": scores,
            "非弱附例": [r["id"] for r in rows if r["标签"] == "非弱"]}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
