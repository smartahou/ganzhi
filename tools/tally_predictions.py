# -*- coding: utf-8 -*-
"""对照统计：纯术数 / 现实主导 / 综合 的应验分布，及"术数增量"(是否超出现实条件)。
读 research/先秦晋代术数预判普查.json；不改主库；不显著≠证伪，报率与不确定。
"""
import json, os
from collections import Counter
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
D=json.load(open(os.path.join(ROOT,"research","先秦晋代术数预判普查.json"),encoding="utf-8"))
C=D["案例"]
def _C(n,k):
    if k<0 or k>n: return 0
    k=min(k,n-k); r=1
    for i in range(k): r=r*(n-i)//(i+1)
    return r
def fisher_p(a,b,c,d):
    # 2x2 [[a,b],[c,d]] two-sided
    n=a+b+c+d; r1=a+b; c1=a+c
    def pr(x): return _C(r1,x)*_C(n-r1,c1-x)/_C(n,c1)
    p0=pr(a); lo=max(0,c1-(n-r1)); hi=min(r1,c1)
    return round(sum(pr(x) for x in range(lo,hi+1) if pr(x)<=p0+1e-12),3)
# 按判断来源
by=Counter(c["判断来源"] for c in C)
print("判断来源分布:",dict(by))
print("\n各来源 × 判定:")
for src in ["纯术数","现实主导","综合","行为效应"]:
    sub=[c for c in C if c["判断来源"]==src]
    j=Counter(c["判定"] for c in sub)
    print(f"  {src:6s} n={len(sub):2d}  {dict(j)}")
# 应验率: 纯术数 vs 现实主导(应验 vs 非应验)
def tab(srcs):
    sub=[c for c in C if c["判断来源"] in srcs and c["判定"]!="行为效应"]
    a=sum(1 for c in sub if c["判定"]=="应验"); n=len(sub)
    return a,n
a1,n1=tab(["纯术数"]); a2,n2=tab(["现实主导","综合"])
print(f"\n纯术数 应验 {a1}/{n1}={a1/n1:.2f}" if n1 else "")
print(f"现实主导+综合 应验 {a2}/{n2}={a2/n2:.2f}" if n2 else "")
# Fisher on 应验 vs 非应验 between 纯术数 and 现实+综合
p=fisher_p(a1,n1-a1,a2,n2-a2)
print(f"  2x2 [[{a1},{n1-a1}],[{a2},{n2-a2}]] Fisher p≈{p}")
# 术数增量
inc=Counter(c["术数增量"] for c in C)
print("\n术数增量分布:",dict(inc))
# 关键: 应验且术数增量='是' 的案例
key=[c["编号"] for c in C if c["判定"]=="应验" and c["术数增量"]=="是"]
print("应验且术数确有独立增量(=是)的案例:",key if key else "无")
# 纯术数落空案例
miss=[c["编号"] for c in C if c["判断来源"]=="纯术数" and c["判定"]=="落空"]
print("纯术数落空案例:",miss)
OUT={"判断来源分布":dict(by),
     "各来源判定":{s:dict(Counter(c["判定"] for c in C if c["判断来源"]==s)) for s in ["纯术数","现实主导","综合","行为效应"]},
     "纯术数应验":[a1,n1],"现实综合应验":[a2,n2],"Fisher_p":p,
     "术数增量":dict(inc),"应验且术数独立增量":key,"纯术数落空":miss}
json.dump(OUT,open(os.path.join(ROOT,"research","术数对照统计.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
