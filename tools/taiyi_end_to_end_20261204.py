# -*- coding: utf-8 -*-
"""
太乙端到端实验：积年 -> 太乙/天目/计神 -> 始击 -> 主客算 -> 大小将 · 2026-12-04

不使用表的太乙宫/天目/计神/主客算输入；只用：
  - 积年（表首相位 epoch=1,937,160，r72=0、mod60=0）；
  - 原典周期规则；
  - 八正宫路径和/始击旋转/大小将归约。
表只作校验，不作输入。
输出：research/taiyi_end_to_end_20261204.json
"""

import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "taiyi_end_to_end_20261204.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import taiyi_algorithm_20261204 as A  # noqa: E402
import taiyi_basics_20261204 as B  # noqa: E402

D = json.load(open(os.path.join(ROOT, "research", "taiyi_72_table_20261204.json"),
                   encoding="utf-8"))

EPOCH = 1937160  # 上元 1,937,281 - 121；r72=0、mod60=0，对应五子元表首相位
PAL_YANG = [1, 2, 3, 4, 6, 7, 8, 9]
PAL_YIN = [9, 8, 7, 6, 4, 3, 2, 1]
SHEN18_YANG = ["武德", "太簇", "阴主", "阴德", "阴德", "大义", "地主", "阳德", "和德",
               "吕申", "高丛", "太阳", "太炅", "太神", "大威", "天道", "大武", "大武"]
SHEN18_YIN = ["吕申", "高丛", "太阳", "太炅", "太炅", "太神", "大威", "天道", "大武",
              "武德", "太簇", "阴主", "阴德", "大义", "地主", "阳德", "和德", "和德"]
BR = "子丑寅卯辰巳午未申酉戌亥"


def state_from_jiyuan(jiyuan, section):
    r = (jiyuan % 360) % 72
    if section == "阳":
        palace = PAL_YANG[(r % 24) // 3]
        tianmu = SHEN18_YANG[r % 18]
        jishen = BR[(2 - r) % 12]
    else:
        palace = PAL_YIN[(r % 24) // 3]
        tianmu = SHEN18_YIN[r % 18]
        jishen = BR[(8 - r) % 12]
    return {"r72": r, "palace": palace, "tianmu": tianmu, "jishen": jishen}


def ten_drop(n):
    if n is None:
        return None
    return n // 10 if n % 10 == 0 else n % 10


ROWS = []
for section, key in (("阳", "yang"), ("阴", "yin")):
    for r in D[key]:
        no = r["no"]
        jiyuan = EPOCH + no - 1
        st = state_from_jiyuan(jiyuan, section)
        tm_pos = A.SHEN_TO_POS.get(st["tianmu"])
        zhu = A.path_sum(tm_pos, st["palace"]) if tm_pos else None
        cand = A.shiji_candidates(st["jishen"], tm_pos) if tm_pos else {}
        ke = {k: A.path_sum(v, st["palace"]) for k, v in cand.items()}
        zhu_da = ten_drop(zhu)
        zhu_can = ten_drop(zhu_da * 3) if zhu_da is not None else None
        ke_da = {k: ten_drop(v) for k, v in ke.items()}
        ke_can = {k: (ten_drop(v * 3) if v is not None else None) for k, v in ke_da.items()}
        ROWS.append({
            "section": section, "no": no, "jiyuan": jiyuan,
            "state": st,
            "palace_ok": st["palace"] == r.get("taiji_palace"),
            "tianmu_ok": st["tianmu"] == A.norm_shen(r.get("tianmu")),
            "jishen_ok": st["jishen"] == (r.get("jishen") or "").strip(),
            "zhu": zhu, "zhu_table": r.get("zhu_suan"),
            "zhu_ok": (zhu == r.get("zhu_suan")) if zhu is not None and r.get("zhu_suan") is not None else None,
            "ke": ke, "ke_table": r.get("ke_suan"),
            "ke_ok": {k: ((v == r.get("ke_suan")) if v is not None and r.get("ke_suan") is not None else None)
                      for k, v in ke.items()},
            "zhu_da": zhu_da, "zhu_da_table": r.get("zhu_da"),
            "zhu_da_ok": (zhu_da == r.get("zhu_da")) if zhu_da is not None and r.get("zhu_da") is not None else None,
            "zhu_can": zhu_can, "zhu_can_table": r.get("zhu_can"),
            "zhu_can_ok": (zhu_can == r.get("zhu_can")) if zhu_can is not None and r.get("zhu_can") is not None else None,
            "ke_da": ke_da, "ke_da_table": r.get("ke_da"),
            "ke_da_ok": {k: ((v == r.get("ke_da")) if v is not None and r.get("ke_da") is not None else None)
                         for k, v in ke_da.items()},
            "ke_can": ke_can, "ke_can_table": r.get("ke_can"),
            "ke_can_ok": {k: ((v == r.get("ke_can")) if v is not None and r.get("ke_can") is not None else None)
                          for k, v in ke_can.items()},
        })


def rate(rows, key):
    vals = [r for r in rows if r.get(key) is not None]
    ok = sum(1 for r in vals if r[key])
    return {"ok": ok, "n": len(vals), "rate": round(ok / len(vals), 4) if vals else None}


def nested_rate(rows, key, cand):
    vals = [r for r in rows if r[key].get(cand) is not None]
    ok = sum(1 for r in vals if r[key][cand])
    return {"ok": ok, "n": len(vals), "rate": round(ok / len(vals), 4) if vals else None}


SUMMARY = {}
for sec in ("阳", "阴", "合"):
    rows = ROWS if sec == "合" else [r for r in ROWS if r["section"] == sec]
    SUMMARY[sec] = {
        "palace": rate(rows, "palace_ok"),
        "tianmu": rate(rows, "tianmu_ok"),
        "jishen": rate(rows, "jishen_ok"),
        "zhu": rate(rows, "zhu_ok"),
        "ke": nested_rate(rows, "ke_ok", "rotate_plus"),
        "zhu_da": rate(rows, "zhu_da_ok"),
        "zhu_can": rate(rows, "zhu_can_ok"),
        "ke_da": nested_rate(rows, "ke_da_ok", "rotate_plus"),
        "ke_can": nested_rate(rows, "ke_can_ok", "rotate_plus"),
    }

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "端到端：积年->状态->始击->主客算->大小将；表只校验不输入。",
        "epoch": EPOCH,
        "epoch_note": "epoch=上元1,937,281-121；r72=0、mod60=0，对应五子元表首相位；不是历史历元定论。",
    },
    "summary": SUMMARY,
    "rows": ROWS,
    "conclusions": [
        "端到端不读表的太乙/天目/计神/主客算；表只作校验。",
        "阳/阴分别按表首相位；epoch=1,937,160 是表相位假设，不是历史纪年。",
        "状态列匹配率、主客算、大小将匹配率见 summary；任何缺失不按 None==None 计正确。",
        "若端到端低于分模块，优先查周期相位/天目重留/计神方向，而非表值。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    print(json.dumps(SUMMARY, ensure_ascii=False, indent=1))
    print("wrote", OUT)
