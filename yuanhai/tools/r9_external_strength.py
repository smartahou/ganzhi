# -*- coding: utf-8 -*-
"""R9j: evaluate unretuned strength baselines on newly located edition candidates."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import paipan
from tools import r9_strength_audit as prior, r9_strength_coverage as coverage

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"


def calendar_consistent(p):
    # Sexagenary parity, five-tiger month stem, five-rat hour stem.
    # This does not establish a real birthday or prove a textual emendation.
    if len(p) != 4 or any(len(g)!=2 or g[0] not in GAN or g[1] not in ZHI for g in p):
        return False
    if any(GAN.index(g[0])%2 != ZHI.index(g[1])%2 for g in p):
        return False
    year, month, day, hour = p
    return (GAN.index(month[0]) == (2*(GAN.index(year[0])%5)+2+(ZHI.index(month[1])-2)%12)%10
            and GAN.index(hour[0]) == (2*(GAN.index(day[0])%5)+ZHI.index(hour[1]))%10)


def run():
    manifest = coverage.read_json("holdout/r9j_candidates.json")
    old = coverage.read_json("kb/cases/cases.json")["cases"]
    old += coverage.read_json("holdout/r5/manifest.json")["cases"]
    seen = {tuple(c["pillars"]) for c in old}
    raw = (ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
    rows = []
    for c in manifest["cases"]:
        p = tuple(c["pillars"])
        assert p not in seen and calendar_consistent(p), c["id"]
        seen.add(p)
        assert not re.search(r"[\s，、年月日時时【】,]*".join(map(re.escape,p)),raw), c["id"]
        assert c["label"] in ("旺","弱") and c["primary_reading"] and c["collation"] and c["witnesses"]
        rows.append({"id":c["id"],"四柱":list(p),"标签":c["label"],
                     **prior.inspect(paipan.build_chart_from_pillars(list(p)))})
    return {"性质":"异本候选新增样本，已见原断、未校影印；冻结旧基线，无调参",
            "命例":rows,"相符统计":coverage.score(rows)}


if __name__ == "__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
