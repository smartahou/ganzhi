# -*- coding: utf-8 -*-
"""别责九课定位：对 戊辰/戊午/丙辰/丁酉/辛酉/辛未/辛丑，扫描 d，
打印四课(rel)与 distinct，复现经典‘干上皆午’与‘四课不全无克’。"""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import liuren_foundations_20261203 as F
import liuren_nine_20261203 as N
B=F.BRANCHES; lessons=F.lessons; jiazi=F.jiazi

def distinct_pairs(L):
    return len({(x["upper"], x["lower_label"]) for x in L})

targets = ["戊辰","戊午","丙辰","丁酉","辛酉","辛未","辛丑"]
n_of = {jiazi(n):n for n in range(60)}
for day in targets:
    n = n_of[day]
    print("\n==", day, "n=",n, "干寄",F.JIGONG[F.STEMS[n%10]], "== 干本五行",F.STEM_ELEM[n%10])
    for d in range(12):
        L=lessons(n,d)
        dn=distinct_pairs(L)
        rels=[x["rel"] for x in L]
        # 干上神
        u1=L[0]["upper"]
        if dn==3:
            haske=any(r!="无" for r in rels)
            print(f"  d={d:2d} 干上={u1} distinct=3 rels={rels} 有克={haske}")
