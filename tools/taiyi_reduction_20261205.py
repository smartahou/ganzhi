# -*- coding: utf-8 -*-
"""太乙数值归约方式对照 · 2026-12-05"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, "research", "taiyi_72_table_20261204.json"), encoding="utf-8"))
OUT = os.path.join(ROOT, "research", "taiyi_reduction_20261205.json")

def r1(n):  # 十用零：非整十取个位，整十取十位
    return n // 10 if n % 10 == 0 else n % 10

def r1b(n):  # 整十以九除（整数除）
    return n // 9 if n % 10 == 0 else n % 10

def r2(n):  # 个位，0作10
    return n % 10 if n % 10 != 0 else 10

def r3(n):  # 数根1-9
    return (n - 1) % 9 + 1

def r4(n):  # mod9，0作9
    m = n % 9
    return 9 if m == 0 else m

METHODS = {"R1_十用零": r1, "R1b_整十以九除": r1b, "R2_个位0作10": r2,
           "R3_数根": r3, "R4_mod9": r4}

def can(n, f):
    d = f(n)
    return f(3 * d)

rows = []
for sec, key in (("阳", "yang"), ("阴", "yin")):
    for r in D[key]:
        rows.append((sec, r))

summary = {}
for name, f in METHODS.items():
    da_ok = da_n = ca_ok = ca_n = 0
    for sec, r in rows:
        for side in ("zhu", "ke"):
            n = r.get(side + "_suan")
            da = r.get(side + "_da")
            ca = r.get(side + "_can")
            if n is not None and da is not None:
                da_n += 1
                da_ok += (f(n) == da)
            if n is not None and ca is not None:
                ca_n += 1
                ca_ok += (can(n, f) == ca)
    summary[name] = {
        "dajiang": {"ok": da_ok, "n": da_n, "rate": round(da_ok / da_n, 4) if da_n else None},
        "canjiang": {"ok": ca_ok, "n": ca_n, "rate": round(ca_ok / ca_n, 4) if ca_n else None},
    }

PAYLOAD = {
    "meta": {"date": "2026-12-05", "scope": "五种数值归约方式的表内匹配率对照；不判吉凶。"},
    "methods": {
        "R1_十用零": "非整十取个位；整十取十位（10→1,20→2,30→3,40→4）",
        "R1b_整十以九除": "非整十取个位；整十取n//9（10–40时与R1同值）",
        "R2_个位0作10": "n%10，整十记10",
        "R3_数根": "(n-1)%9+1",
        "R4_mod9": "n%9，0作9",
    },
    "summary": summary,
    "conclusions": [
        "R1与R1b在1–40上同值，表内无法区分；原典‘整十以九除’若指整数除9，与取十位观测等价。",
        "R2只在整十处分叉（10/20/30/40记10/20/30/40），表例用1–4，故R2不成立。",
        "R3/R4对所有非整十值也改变（如32→5），表内匹配率明显下降；说明原典归约是个位制，不是数根/mod9。",
        "不同归约方式确实产生不同格局；但R1/R1b这一组在太乙算域内不可区分。",
    ],
}
if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    print("wrote", OUT)
