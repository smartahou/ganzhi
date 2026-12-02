# -*- coding: utf-8 -*-
# 独立复核 DeepSeek 关键结构断言（自实现纳甲，不用其底稿）
from itertools import combinations
TRI={(1,1,1):"乾",(1,1,0):"兑",(1,0,1):"离",(1,0,0):"震",(0,1,1):"巽",(0,1,0):"坎",(0,0,1):"艮",(0,0,0):"坤"}
INNER={"乾":("子","寅","辰"),"兑":("巳","卯","丑"),"离":("卯","丑","亥"),"震":("子","寅","辰"),"巽":("丑","亥","酉"),"坎":("寅","辰","午"),"艮":("辰","午","申"),"坤":("未","巳","卯")}
OUTER={"乾":("午","申","戌"),"兑":("亥","酉","未"),"离":("酉","未","巳"),"震":("午","申","戌"),"巽":("未","巳","卯"),"坎":("申","戌","子"),"艮":("戌","子","寅"),"坤":("丑","亥","酉")}
CHONG={frozenset(p) for p in [("子","午"),("丑","未"),("寅","申"),("卯","酉"),("辰","戌"),("巳","亥")]}
HE={frozenset(p) for p in [("子","丑"),("寅","亥"),("卯","戌"),("辰","酉"),("巳","申"),("午","未")]}
def bits(n): return tuple((n>>i)&1 for i in range(6))
def hz(b):
    lo=TRI[(b[0],b[1],b[2])]; up=TRI[(b[3],b[4],b[5])]
    return list(INNER[lo])+list(OUTER[up])
def cls(b):
    z=hz(b); pr=[frozenset((z[0],z[3])),frozenset((z[1],z[4])),frozenset((z[2],z[5]))]
    if all(p in CHONG for p in pr): return "冲"
    if all(p in HE for p in pr): return "合"
    return "普"
def flip(b,S):
    l=list(b)
    for i in S: l[i]^=1
    return tuple(l)
# 1) 冲合互变图
nodes=[n for n in range(64) if cls(bits(n)) in ("冲","合")]
adj={n:set() for n in nodes}
for n in nodes:
    for i in range(6):
        m=n^(1<<i)
        if m in adj and cls(bits(m))!=cls(bits(n)) and {cls(bits(n)),cls(bits(m))}=={"冲","合"}:
            adj[n].add(m); adj[m].add(n)
edges=sum(len(adj[n]) for n in nodes)//2
deg={n:len(adj[n]) for n in nodes}
# components
seen=set(); comps=[]
for n in nodes:
    if n in seen: continue
    st=[n]; seen.add(n); c=[]
    while st:
        x=st.pop(); c.append(x)
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    comps.append(sorted(c))
print("冲合互变图: 节点=%d 边=%d"%(len(nodes),edges))
print("度分布: 度0=%d 度1=%d 度2=%d"%(sum(1 for n in nodes if deg[n]==0),sum(1 for n in nodes if deg[n]==1),sum(1 for n in nodes if deg[n]==2)))
print("连通分量大小:",sorted([len(c) for c in comps],reverse=True))
for c in comps:
    print("   comp(%d):"%len(c), [cls(bits(n)) for n in c])
# 2) k<=2 签名与不可区分组: signature over subsets |S|<=k
def sig(n,k):
    b=bits(n); out=[]
    for s in range(k+1):
        for S in combinations(range(6),s):
            out.append(cls(flip(b,S)))
    return tuple(out)
for k in [0,1,2,3]:
    groups={}
    for n in range(64): groups.setdefault(sig(n,k),[]).append(n)
    print("k<=%d: 不同签名类数=%d"%(k,len(groups)))
# 3) k=2 的不可区分组(大小>=2)
groups={}
for n in range(64): groups.setdefault(sig(n,2),[]).append(n)
multi=[g for g in groups.values() if len(g)>=2]
print("k<=2 合并组数=%d, 各组大小=%s"%(len(multi),sorted([len(g) for g in multi],reverse=True)))
# 4) 三合 mod4 陪集
idx="子丑寅卯辰巳午未申酉戌亥"
tri=[("申","子","辰"),("寅","午","戌"),("巳","酉","丑"),("亥","卯","未")]
print("三合 mod4 陪集校验:")
for t in tri:
    r=[idx.index(x)%4 for x in t]; print("  ",t,"-> mod4=",r)
