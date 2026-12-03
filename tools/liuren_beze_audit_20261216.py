# -*- coding: utf-8 -*-
"""别责九课核对：为何 720 空间只出 4 态，歌诀却言‘刚三柔六共九课’。
列出所有 四课不全(distinct=3) 且无课内克的 (日,d) 态及其归属。"""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import liuren_foundations_20261203 as F
import liuren_nine_20261203 as N
B=F.BRANCHES; jiazi=F.jiazi; lessons=F.lessons

def distinct_pairs(L):
    return len({(x["upper"], x["lower_label"]) for x in L})

rows=[]
for n in range(60):
    for d in range(12):
        if d in (0,6): continue
        L=lessons(n,d)
        pool,base=N.course_candidates(L)
        dn=distinct_pairs(L)
        if dn==3 and not pool:
            isbz=N.is_bazhuan(n,d)
            u,det=N.yaoke(n,d,L)
            hasyao = (u is not None) or bool(det.get("candidates"))
            # 期三合方向候选
            rows.append((jiazi(n),d,"刚" if (n%10)%2==0 else "柔",isbz,hasyao,u))

# 全部 distinct=3 无课内克
print("distinct=3 且无课内克 的状态：", len(rows))
for r in rows:
    print("  ", r)

# 再放宽：所有 distinct=3 的状态（不论有无克），看日集合
alld=set(); cnt=0
for n in range(60):
    for d in range(12):
        L=lessons(n,d)
        if distinct_pairs(L)==3:
            cnt+=1; alld.add(jiazi(n))
print("\n所有 distinct=3 状态数：", cnt, "涉及日数", len(alld))
print("涉及日：", sorted(alld))
