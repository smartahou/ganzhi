# -*- coding: utf-8 -*-
"""生成 protocol/sample_report.json：DeepSeek 可视化对接示例。"""
import io
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
from yuanhai.engine import engine  # noqa: E402

rep = engine.analyze(1990, 5, 20, 14, 30, gender="M", liunian_year=2026)
rep2 = engine.analyze_pillars("辛丑", "乙未", "乙卯", "丙子",
                              liunian_ganzhi="丙午", dayun_ganzhi="甲午")

dest = os.path.join(ROOT, "yuanhai", "protocol")
if not os.path.isdir(dest):
    os.makedirs(dest)
with io.open(os.path.join(dest, "sample_report.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)
with io.open(os.path.join(dest, "sample_case_report.json"), "w", encoding="utf-8") as f:
    json.dump(rep2, f, ensure_ascii=False, indent=2)
print("rules:", len(rep["rules"]), "conclusions:", len(rep["conclusions"]))
