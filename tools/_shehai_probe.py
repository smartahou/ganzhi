# -*- coding: utf-8 -*-
"""临时：检验涉害法两种计数约定对《六壬大全》课经三例的复现。"""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import liuren_foundations_20261203 as L0
import liuren_nine_20261203 as LN

B = L0.BRANCHES; BIDX = L0.BIDX
STEM_ELEM = L0.STEM_ELEM
BR_ELEM = L0.BRANCH_ELEM
def ke(a,b): return (L0.ELEM_IDX[b]-L0.ELEM_IDX[a])%5==2

# 寄宫干元素，两种约定：己未 vs 己午
def jigan_map(ji_at):
    # 返回 branch_index -> [stem elements]
    m = {i: [] for i in range(12)}
    pairs = [("甲","寅"),("乙","辰"),("丙","巳"),("丁","未"),
             ("戊","巳"),("己", ji_at),("庚","申"),("辛","戌"),("壬","亥"),("癸","丑")]
    for s, b in pairs:
        m[BIDX[b]].append(STEM_ELEM[L0.STEMS.index(s)])
    return m

def depth(upper, d, ji_map, include_start, count_branch_elem, forward=True):
    up_elem = BR_ELEM[BIDX[upper]]
    home = BIDX[upper]
    p = (home - d) % 12
    q = p
    cnt = 0
    first = True
    steps = 0
    while True:
        if q == home:
            break
        if (not first) or include_start:
            if count_branch_elem and ke(BR_ELEM[q], up_elem):
                cnt += 1
            for e in ji_map[q]:
                if ke(e, up_elem):
                    cnt += 1
        first = False
        q = (q + (1 if forward else -1)) % 12
        steps += 1
        if steps > 13:
            break
    return cnt, p

def candidates(n, d):
    L = LN.lessons(n, d)
    xia = [x for x in L if x["rel"]=="下贼上"]
    shang = [x for x in L if x["rel"]=="上克下"]
    pool = xia if xia else shang
    if not pool or len(pool)==1:
        return None
    # 比用
    par=(n%10)%2
    same=[x for x in pool if BIDX[x["upper"]]%2==par]
    if len(same)==1:
        return None
    return pool

def pick(pool, n, d, ji_map, include_start, count_branch_elem):
    rows=[]
    for x in pool:
        dep,p=depth(x["upper"],d,ji_map,include_start,count_branch_elem)
        idx=p
        rank = 0 if idx in {2,5,8,11} else (1 if idx in {0,3,6,9} else 2)
        rows.append((x["upper"],dep,p,rank))
    md=max(r[1] for r in rows)
    cand=[r for r in rows if r[1]==md]
    mr=min(r[3] for r in cand)
    cand2=[r for r in cand if r[3]==mr]
    if len(cand2)==1: return cand2[0][0], rows
    # 刚日干上/柔日支上
    anchor = LN.lessons(n,d)[2]["upper"] if (n%10)%2==1 else LN.lessons(n,d)[0]["upper"]
    names={r[0] for r in cand2}
    if anchor in names: return anchor, rows
    return cand2[0][0], rows

def n_of(gz):
    s=gz[0]; b=gz[1]
    for n in range(60):
        if L0.STEMS[n%10]==s and B[ n%12]==b: return n
    return None

cases=[("丁卯","丑","亥","亥"),("庚戌","辰","申","辰"),("甲午","辰","午","辰")]
for ji_at in ["未","午"]:
    jm=jigan_map(ji_at)
    print("== 己寄", ji_at, "==")
    for (gz,shi,jiang,expected) in cases:
        n=n_of(gz); d=(BIDX[jiang]-BIDX[shi])%12
        pool=candidates(n,d)
        if pool is None:
            print(gz, "no-tie/比用"); continue
        for inc in [True,False]:
            for cbe in [True,False]:
                name,rows=pick(pool,n,d,jm,inc,cbe)
                mark="OK" if name==expected else "  "
                print(f"{gz} {shi}时{jiang}将 exp={expected} inc={inc} br={cbe} -> {name} {mark} depths={rows}")
