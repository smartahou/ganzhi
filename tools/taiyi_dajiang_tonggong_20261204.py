# -*- coding: utf-8 -*-
"""验证并推导 ChatGPT 命题：'两目≠太乙 且 两算非整十 时，主客大将同宫 = f(两目相对位置)，与太乙宫无关'.
2026-12-04。数据与 tools/taiyi_zhusuan_full_20261204.py 一致。"""
RING=[("地主","子",True,8),("阳德","丑",False,0),("和德","艮",True,3),("吕申","寅",False,0),
 ("高丛","卯",True,4),("太阳","辰",False,0),("太炅","巽",True,9),("太神","巳",False,0),
 ("大威","午",True,2),("天道","未",False,0),("大武","坤",True,7),("武德","申",False,0),
 ("太蔟","酉",True,6),("阴主","戌",False,0),("阴德","乾",True,1),("大义","亥",False,0)]
def is_z(i): return RING[i][2]
def gs(i): return RING[i][3]
GONG2POS={1:14,2:8,3:2,4:4,6:12,7:10,8:0,9:6}  # 太乙真实只能在这8个正宫位
def suan(a,ty):
    total=gs(a) if is_z(a) else 1
    if a==ty: return total
    i=(a+1)%16
    while i!=ty:
        if is_z(i): total+=gs(i)
        i=(i+1)%16
    return total
def dajiang(s):
    r=s%10
    return r if r!=0 else s%9
def arcsum(i,j):
    """顺行 arc (i, j] 内正宫宫数和(不含起点i,含终点j若正);用于 D 的 W。"""
    s=0; k=(i+1)%16
    while k!=(j+1)%16:   # 走 i+1,...,j
        if is_z(k): s+=gs(k)
        k=(k+1)%16
    return s

# 枚举全部 (天目A, 始击B, 太乙T)
records=[]   # (A,B,T, same, W)
valid_cfg=0
per_AB={}    # (A,B)-> set of same values over T
for T in GONG2POS.values():          # 太乙在8正宫位
    for A in range(16):
        if A==T: continue
        for B in range(16):
            if B==T: continue
            zs=suan(A,T); ks=suan(B,T)
            if zs%10==0 or ks%10==0:     # 整十排除
                continue
            valid_cfg+=1
            same = (dajiang(zs)==dajiang(ks))
            W = arcsum(A,B)
            records.append((A,B,T,same,W))
            per_AB.setdefault((A,B),set()).add(same)

# 检查1: 每个(A,B)在合法T下 same 是否恒定
nonconst=[(a,b,s) for (a,b),s in per_AB.items() if len(s)>1]
print("合法 (A,B,T) 配置数 =", valid_cfg)
print("出现过的不同(A,B)对数 =", len(per_AB))
print("same 随太乙T变化的(A,B)对(应=0) :", len(nonconst), nonconst[:5])

# 检查2: same == ((主算-客算)%10==0) 是否恒成立 (差值T不变=>应为0违例)
err=0; errsamp=[]
for (A,B,T,same,W) in records:
    if same != (((suan(A,T)-suan(B,T))%10)==0):
        err+=1
        if len(errsamp)<6: errsamp.append((A,B,T,same,suan(A,T)-suan(B,T)))
print("\n判据 same == ((主算-客算)%10==0) 违例数(应=0):", err, errsamp)

# 恒同宫(主客大恒同宫,与太乙无关)的(A,B)对计数
tong=[ (A,B) for (A,B),s in per_AB.items() if s=={True} ]
cnt_tong=sum(1 for (A,B,T,same,W) in records if same)
print("恒同宫的(A,B)对数:", len(tong), "/", len(per_AB))
print("恒同宫的配置(A,B,T)数(即全部same=True的记录):", cnt_tong, "/", len(records))
print("恒同宫对示例:", [(RING[a][0],RING[b][0]) for (a,b) in tong[:12]])

# 检查3: 直接验证 D(T)=suan(A,T)-suan(B,T) 在 ±W 间(符号随T)
badD=0
for (A,B) in per_AB:
    Ws=set()
    for T in GONG2POS.values():
        if T==A or T==B: continue
        zs=suan(A,T); ks=suan(B,T)
        if zs%10==0 or ks%10==0: continue
        Ws.add((zs-ks))
    W=arcsum(A,B)
    # 所有 D 应 ∈ {W, -W}
    if not Ws.issubset({W%1000, (-W)%1000, W, -W}):
        # 用绝对值近似检查
        if not all(abs(d)==W or abs(d)==W for d in Ws):
            badD+=1
print("\nD(T)∉{±W} 的(A,B)数(应=0，允许环长差):", badD)

# W 的取值分布
from collections import Counter
Wdist=Counter()
for (A,B) in per_AB:
    Wdist[arcsum(A,B)%10]+=1
print("\n各(A,B)的 W mod10 分布:", dict(sorted(Wdist.items())))
print("其中 W≡0(mod10) 的(A,B)对(即主客大恒同宫):", sum(1 for (A,B) in per_AB if arcsum(A,B)%10==0), "/", len(per_AB))

# 打印若干示例
print("\n示例(同一(A,B)跨不同太乙T, 主客大是否同宫恒定):")
for (A,B) in list(per_AB)[:4]:
    nameA=RING[A][0]; nameB=RING[B][0]
    rows=[]
    for T in sorted(GONG2POS.values()):
        if T==A or T==B: continue
        zs=suan(A,T); ks=suan(B,T)
        if zs%10==0 or ks%10==0: continue
        rows.append((RING[T][0],zs,dajiang(zs),ks,dajiang(ks),dajiang(zs)==dajiang(ks)))
    print(f"  天目{nameA}-始击{nameB} W={arcsum(A,B)} W%10={arcsum(A,B)%10}:", rows)
