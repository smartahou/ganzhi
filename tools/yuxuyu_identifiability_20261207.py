# -*- coding: utf-8 -*-
"""禹须臾：四分周期 P 的可辨识区间（2026-12-07，批次 r7）

边界条件：
  3 < b ≤ 4
  10 < b+P/4 ≤ 11
  18 < b+P/2 ≤ 19
  25 < b+3P/4 ≤ 26

求可行 (P,b)，并比较 P=30 理想月、29.5306 朔望月、29 小月。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "yuxuyu_identifiability_20261207.json")


def feasible(P):
    lo = max(3.0, 10 - P / 4, 18 - P / 2, 25 - 3 * P / 4)
    hi = min(4.0, 11 - P / 4, 19 - P / 2, 26 - 3 * P / 4)
    return {"P": P, "b_low_exclusive": lo, "b_high_inclusive": hi,
            "feasible": lo < hi, "width": max(0.0, hi - lo)}


def main():
    tests = [28.0, 28.5, 29.0, 29.5306, 30.0, 30.5, 92 / 3, 31.0, 32.0]
    rows = [feasible(P) for P in tests]
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r7",
                 "scope": "禹须臾四分周期/相位的可辨识区间；只用边界不等式，不重复120/120拟合。"},
        "inequalities": ["3 < b ≤ 4", "10 < b+P/4 ≤ 11",
                         "18 < b+P/2 ≤ 19", "25 < b+3P/4 ≤ 26"],
        "range": {"lower_exclusive": 28, "upper_exclusive": 92 / 3,
                  "proof": "由(3)-(2): P/4>7 ⇒ P>28；由 b>3 与 b+3P/4≤26 ⇒ 3P/4<23 ⇒ P<92/3。反向：区间内可取 b 满足四式。"},
        "candidates": rows,
        "identifiability": {
            "P30": "可行；b∈(3,3.5]",
            "P295306": "可行；b∈(3.2347,3.61735]",
            "P29": "可行；b∈(3.5,3.75]；但30日表少一日，116单元，原文未attested",
            "conclusion": "30日理想月与29.5306朔望月都可通过相位b精确生成校读表；仅凭拟合不能辨识历史原型。"
        },
        "azimuth_correction": {
            "wrong": "az=180+H 只在赤道/天体在赤道/特殊几何下近似成立，不是一般地平方位角公式。",
            "general": "sin h=sinφ sinδ+cosφ cosδ cosH；sin A=−cosδ sinH/cos h，cos A=(sinδ−sinφ sinh)/(cosφ cosh)。",
            "distinguish": "几何示意（四方向）≠理想月相（P、相位）≠真实天文（φ、δ、H、季节）。固定30日表是理想化，不是精密天文历表。",
            "note": "任何额外拟合参数必须登记；本轮不引入新参数。"
        }
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in rows:
        print(r)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
