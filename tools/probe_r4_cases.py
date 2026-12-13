# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "yuanhai"))
from engine import engine

CASES = [
    ("C-YH-019 葛参政(日刃得官)", ["壬申", "壬子", "戊午", "乙卯"]),
    ("C-YH-020 时杀合杀", ["辛丑", "乙未", "乙卯", "丙子"]),
    ("C-YH-021 刑合淫亡", ["丙子", "辛卯", "丙子", "辛卯"]),
    ("C-YH-022 倒食木局", ["丁未", "丁未", "己亥", "丁卯"]),
    ("C-YH-023 官印两全", ["戊戌", "庚申", "癸酉", "庚申"]),
    ("C-YH-024 伤官见财", ["戊子", "丁巳", "甲辰", "丙寅"]),
]
SHOW = ("R-YR-01", "R-HJ-01", "R-CG-01", "R-HG-01", "R-YL-01", "R-GJ-01", "R-YS-01", "R-SS-01")

for name, gz in CASES:
    rep = engine.analyze_pillars(gz[0], gz[1], gz[2], gz[3], gender="M")
    print("=" * 70)
    print(name, "|", " ".join(gz))
    for t in rep["rules"]:
        if t["rule_id"] in SHOW and t["status"] == "triggered":
            print("  [{}] {}".format(t["rule_id"], t["conclusion"]))

# 端到端历法路径冒烟
rep2 = engine.analyze(1990, 6, 15, 10)
print("ANALYZE_OK", len(rep2["rules"]), "rules")

# 端到端历法路径冒烟
rep = engine.analyze(1990, 6, 15, 10)
print("ANALYZE_OK", len(rep["rules"]), "rules")