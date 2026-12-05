# -*- coding: utf-8 -*-
"""排查奇门旨归案例的闰月、日干支与节气边界问题。"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import sxtwl
import qimen_core as qc

tests = [
    ("QZG-15", 1887, 4, 8), ("QZG-15-leap", 1887, 4, 8, True),
    ("QZG-15-1827", 1827, 4, 8), ("QZG-15-1827-leap", 1827, 4, 8, True),
    ("QZG-23", 1885, 8, 8), ("QZG-23-leap", 1885, 8, 8, True),
    ("QZG-23-1825", 1825, 8, 8), ("QZG-23-1825-leap", 1825, 8, 8, True),
]
for t in tests:
    name, y, m, d = t[:4]
    leap = t[4] if len(t) > 4 else False
    try:
        x = sxtwl.fromLunar(y, m, d, leap)
        sy, sm, sd = int(x.getSolarYear()), int(x.getSolarMonth()), int(x.getSolarDay())
        print(name, "->", (sy, sm, sd), qc.day_gz(sy, sm, sd), "leapFlag", x.isLunarLeap())
    except Exception as e:
        print(name, "ERR", e)

print("--- term proximity for mismatches ---")
for cid, y, m, d in [("QZG-02",1855,6,22),("QZG-03",1876,1,13),("QZG-05",1876,2,15),
                     ("QZG-06",1876,2,16),("QZG-12",1885,3,19),("QZG-16",1888,10,7),
                     ("QZG-22",1892,8,30),("QZG-23",1885,9,16),("QZG-25",1880,10,17)]:
    j = qc.jdn(y,m,d)
    js = qc.terms(y)
    near = sorted(js, key=lambda r: abs(r["jdn"]-j))[:2]
    print(cid, (y,m,d), "jdn", j, [(r["name"], r["solar"], r["jdn"]-j) for r in near])
