# -*- coding: utf-8 -*-
"""校验：yuanhai 下全部 JSON 可解析 + 覆盖清单字段。"""
import glob
import io
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ok = True
for p in glob.glob(os.path.join(ROOT, "yuanhai", "**", "*.json"), recursive=True):
    try:
        json.load(io.open(p, encoding="utf-8"))
    except Exception as e:  # noqa
        ok = False
        print("BAD JSON", p, e)
print("json files checked OK" if ok else "JSON ERRORS")

cov = json.load(io.open(os.path.join(ROOT, "yuanhai", "coverage", "coverage.json"), encoding="utf-8"))
print("coverage:", cov["summary"]["studied"], "/", cov["summary"]["total_chapters"],
      "ratio", cov["summary"]["coverage_ratio"])
