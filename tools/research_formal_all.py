# -*- coding: utf-8 -*-
"""一键：正式统计 → 独立盲评对照层 → 由 JSON 自动生成 Markdown 报告。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import research_formal
import build_blind_eval

research_formal.main()
build_blind_eval.main()

import research_formal_report  # noqa: E402,F401  (导入即生成报告)
import research_deepdive  # noqa: E402,F401  (导入即生成专题报告)
print("ALL DONE")
