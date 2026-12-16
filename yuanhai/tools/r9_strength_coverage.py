# -*- coding: utf-8 -*-
"""R9i: coverage audit of source labels and already-used case inventory.

R9a is kept unchanged as a historical baseline. No refitting, no new
independent holdout, and no rewriting of the R4/R5 frozen answers.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import paipan
from tools import r9_strength_audit as previous

GANZHI = r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]"
MODELS = ("计数基线","月支基线","全藏根基线","本气根基线")
# Explicitly label omissions in the known development set; not a new test set.
SUPPLEMENT = {
    "C-YH-006": ("故身旺能当其财", "正财篇原文；原命例摘要省略"),
    "C-YH-024": ("然甲木身亦旺", "正财篇原文；原命例摘要省略"),
}
# Scope review before comparison; these remain in inclusive statistics.
QUALIFIED = {
    "C-YH-012": "身弱于亥：坐支局部与后续会局压力",
    "C-YH-013": "身食俱旺：原文随后论壬伤丙与申冲寅",
    "C-YH-018": "身弱难敌：相对克身压力",
}


def read_json(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"))


def score(rows):
    return {m: {"一致": sum(r[m]==r["标签"] for r in rows),
                "相反": sum(r[m]!=r["标签"] and r[m] in ("旺","弱") for r in rows),
                "中间态": sum(r[m]=="中" for r in rows), "总数":len(rows)}
            for m in MODELS}


def run():
    raw = (ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
    cases = {c["id"]:c for c in read_json("kb/cases/cases.json")["cases"]}
    holdouts = read_json("holdout/r5/manifest.json")["cases"]
    dev = {tuple(c["pillars"]) for c in cases.values() if all(c["pillars"])}
    used = {tuple(c["pillars"]) for c in holdouts}
    bracketed = [tuple(re.findall(GANZHI,m.group(0))) for m in
                 re.finditer(r"【(?:"+GANZHI+r"[，、 ,　]*){4}】",raw)]
    unregistered = set(bracketed)-dev-used
    baseline = previous.run()
    rows = [dict(r) for r in baseline["命例"] if r["标签"] in ("旺","弱")]
    for cid,(anchor,reason) in SUPPLEMENT.items():
        case = cases[cid]
        assert anchor not in case["stated_judgment"]
        marker = "【"+"，".join(case["pillars"])+"】"
        i = raw.index(marker)
        para = raw[i:].split("\n\n")[0]
        assert anchor in para, (cid,anchor)
        rows.append({"id":cid,"四柱":case["pillars"],"标签":"旺","原文锚点":anchor,
                     "范围":reason,"原文定位":"YH-P-016 固定A本 论正财",
                     **previous.inspect(paipan.build_chart_from_pillars(case["pillars"]))})
    assert len({tuple(r["四柱"]) for r in rows}) == len(rows)
    for r in rows:
        r["范围限定"] = QUALIFIED.get(r["id"])
    narrow = [r for r in rows if r["id"] not in QUALIFIED]
    return {"性质":"已知开发集标签补漏与范围敏感性；非独立预测",
            "登记完整去重四柱":len(dev), "旧R5四柱":len(used),
            "A本括号四柱出现数":len(bracketed),
            "A本括号四柱独立数":len(set(bracketed)),
            "未登记且未用于R5": [list(x) for x in sorted(unregistered)],
            "旧八例":baseline["旺弱八例比较"],
            "补漏十例":score(rows),
            "严格全局措辞七例（敏感性）":score(narrow),
            "限定范围":QUALIFIED,"命例":rows,
            "限制":"扫描仅指固定A本明确括号四柱格式；其他格式与异本待查。R5已使用，不是新盲测。保留004非弱附例，不计作旺。未调整阈值或选择最终模型。"}


if __name__ == "__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
