# -*- coding: utf-8 -*-
"""
太乙七十二局逐列复现 v0.1 · 2026-12-04

输入：research/taiyi_72_table_20261204.json（独立解析的《太乙秘书》阳/阴各71局）
验证：
  A. 太乙宫：阳 1,2,3,4,6,7,8,9 三年一移；阴 9,8,7,6,4,3,2,1。
  B. 天目：阳 SHEN18；阴 吕申起、巽/艮重留。
  C. 计神：阳起寅逆行；阴起申逆行。
  D. 大将/参将：从主/客算独立推导（十用零；参将三因之再十用零）。
主算/客算本身仍作为表输入，不反拟合。
输出：research/taiyi_72_verify_20261204.json
"""

import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, "research", "taiyi_72_table_20261204.json")
OUT = os.path.join(ROOT, "research", "taiyi_72_verify_20261204.json")

D = json.load(open(TABLE, encoding="utf-8"))
PAL_YANG = [1, 2, 3, 4, 6, 7, 8, 9]
PAL_YIN = [9, 8, 7, 6, 4, 3, 2, 1]
SHEN18_YANG = ["武德", "太簇", "阴主", "阴德", "阴德", "大义", "地主", "阳德", "和德",
               "吕申", "高丛", "太阳", "太炅", "太神", "大威", "天道", "大武", "大武"]
SHEN18_YIN = ["吕申", "高丛", "太阳", "太炅", "太炅", "太神", "大威", "天道", "大武",
              "武德", "太簇", "阴主", "阴德", "大义", "地主", "阳德", "和德", "和德"]
B = "子丑寅卯辰巳午未申酉戌亥"


def norm_tianmu(s):
    if not s:
        return s
    s = s.replace("大簇", "太簇").replace("大族", "太簇").replace("大炅", "太炅").replace("太昊", "太炅").replace("太灵", "太炅")
    s = s.replace("大神", "太神")
    s = s.replace("文昌将临", "").strip()
    known = set(SHEN18_YANG) | set(SHEN18_YIN)
    for suffix in ("神", "宫"):
        if s.endswith(suffix) and s[:-1] in known:
            s = s[:-1]
    return s.strip()


def shi_yong_ling(n):
    """十用零：个位；个位为0时去0取十位（10->1, 40->4）。"""
    if n is None:
        return None
    if n % 10 == 0:
        return n // 10
    return n % 10


def can_jiang(da):
    if da is None:
        return None
    return shi_yong_ling(da * 3)


def verify_rows(rows, section):
    out = []
    for r in rows:
        no = r["no"]
        exp_pal = (PAL_YANG if section == "阳" else PAL_YIN)[((no - 1) % 24) // 3]
        exp_tm = (SHEN18_YANG if section == "阳" else SHEN18_YIN)[(no - 1) % 18]
        exp_js = B[((2 if section == "阳" else 8) - (no - 1)) % 12]
        got_tm = norm_tianmu(r["tianmu"])
        out.append({
            "section": section, "no": no,
            "palace": r["taiji_palace"], "palace_ok": r["taiji_palace"] == exp_pal,
            "tianmu": got_tm, "tianmu_expected": exp_tm, "tianmu_ok": got_tm == exp_tm,
            "jishen": r["jishen"], "jishen_expected": exp_js,
            "jishen_ok": r["jishen"] == exp_js,
            "zhu_suan": r["zhu_suan"],
            "zhu_da": r["zhu_da"], "zhu_da_exp": shi_yong_ling(r["zhu_suan"]),
            "zhu_da_ok": r["zhu_da"] == shi_yong_ling(r["zhu_suan"]),
            "zhu_can": r["zhu_can"], "zhu_can_exp": can_jiang(shi_yong_ling(r["zhu_suan"])),
            "zhu_can_ok": r["zhu_can"] == can_jiang(shi_yong_ling(r["zhu_suan"])),
            "ke_suan": r["ke_suan"],
            "ke_da": r["ke_da"], "ke_da_exp": shi_yong_ling(r["ke_suan"]),
            "ke_da_ok": r["ke_da"] == shi_yong_ling(r["ke_suan"]),
            "ke_can": r["ke_can"], "ke_can_exp": can_jiang(shi_yong_ling(r["ke_suan"])),
            "ke_can_ok": r["ke_can"] == can_jiang(shi_yong_ling(r["ke_suan"])),
        })
    return out


ROWS = verify_rows(D["yang"], "阳") + verify_rows(D["yin"], "阴")


def summary(rows, name):
    fields = ["palace_ok", "tianmu_ok", "jishen_ok",
              "zhu_da_ok", "zhu_can_ok", "ke_da_ok", "ke_can_ok"]
    out = {}
    for f in fields:
        key = f.replace("_ok", "")
        if key in ("palace", "tianmu"):
            vals = [r for r in rows if r.get(key) is not None]
        elif key == "jishen":
            vals = [r for r in rows if r.get(key)]
        else:
            vals = [r for r in rows if r.get(key) is not None and r.get(key + "_exp") is not None]
        ok = sum(1 for r in vals if r[f])
        out[f] = {"ok": ok, "n": len(vals), "rate": round(ok / len(vals), 4) if vals else None}
    return out


SUMMARY = {
    "阳": summary([r for r in ROWS if r["section"] == "阳"], "阳"),
    "阴": summary([r for r in ROWS if r["section"] == "阴"], "阴"),
    "合": summary(ROWS, "合"),
}

MISMATCH = {
    "palace": [r for r in ROWS if not r["palace_ok"]],
    "tianmu": [r for r in ROWS if not r["tianmu_ok"]],
    "jishen": [r for r in ROWS if not r["jishen_ok"]],
    "zhu_da": [r for r in ROWS if r["zhu_da"] is not None and not r["zhu_da_ok"]],
    "zhu_can": [r for r in ROWS if r["zhu_can"] is not None and not r["zhu_can_ok"]],
    "ke_da": [r for r in ROWS if r["ke_da"] is not None and not r["ke_da_ok"]],
    "ke_can": [r for r in ROWS if r["ke_can"] is not None and not r["ke_can_ok"]],
}

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "B-太乙-01 v0.1：太乙宫/天目/计神/大小将逐列复现；主客算仍作表输入。",
        "source": "《太乙秘书》七十二局 + 《太乙金镜式经》卷01–02规则；局60在源文本缺失。",
    },
    "rows": ROWS,
    "summary": SUMMARY,
    "mismatch_counts": {k: len(v) for k, v in MISMATCH.items()},
    "mismatch_examples": {k: v[:8] for k, v in MISMATCH.items()},
    "missing": {"阳": D.get("missing_yang"), "阴": D.get("missing_yin")},
    "conclusions": [
        "太乙宫、天目、计神三列由独立周期规则复现；匹配率见 summary。",
        "大将/参将由算数按‘十用零；参将三因之再十用零’独立推导；匹配率见 summary，不等同于主客算公式已验证。",
        "主算/客算仍作为表输入，未反拟合；因此本实验不声称已完成 B-太乙-01。",
        "源文本阳局/阴局均缺第60局；已登记，不补默认值。",
        "三奇/六仪等太乙其他层未接入。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1)
    print("summary", json.dumps(SUMMARY, ensure_ascii=False, indent=1))
    print("mismatch", {k: len(v) for k, v in MISMATCH.items()})
    for r in ROWS:
        if not r["zhu_can_ok"] and r["zhu_can"] is not None:
            print("zhu_can mismatch", r["section"], r["no"], r["zhu_suan"], r["zhu_can"], r["zhu_can_exp"])
            break
    print("wrote", OUT)
