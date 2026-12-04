# -*- coding: utf-8 -*-
"""§一 纠正: 撤回'整数差恒定', 核实 mod40/mod10 不变量 + §二 五福算例复现。2026-12-04"""
RING=[("地主","子",True,8),("阳德","丑",False,0),("和德","艮",True,3),("吕申","寅",False,0),
 ("高丛","卯",True,4),("太阳","辰",False,0),("太炅","巽",True,9),("太神","巳",False,0),
 ("大威","午",True,2),("天道","未",False,0),("大武","坤",True,7),("武德","申",False,0),
 ("太蔟","酉",True,6),("阴主","戌",False,0),("阴德","乾",True,1),("大义","亥",False,0)]
NAME={r[0]:i for i,r in enumerate(RING)}; NAME.update({r[1]:i for i,r in enumerate(RING)})
GONG2POS={1:14,2:8,3:2,4:4,6:12,7:10,8:0,9:6}
def is_z(i): return RING[i][2]
def gs(i): return RING[i][3]
def suan(a,ty):
    total=gs(a) if is_z(a) else 1
    if a==ty: return total
    i=(a+1)%16
    while i!=ty:
        if is_z(i): total+=gs(i)
        i=(i+1)%16
    return total

# ---- 1) ChatGPT 反例 ----
print("=== 1) ChatGPT 反例核实 ===")
A=NAME["子"]; B=NAME["卯"]
for g,nm in [(2,"艮(太乙3宫)"),(6,"巽(太乙9宫)")]:
    zs=suan(A,g); ks=suan(B,g)
    print(f"  天目子/始击卯, 太乙{nm}: 主算{zs} 客算{ks} 差{zs-ks}")

# ---- 2) mod40 / mod10 不变 vs 整数差变 ----
print("\n=== 2) 对全部(A,B)检查: 整数差/mod40/mod10 是否随太乙T变 ===")
bad_int=bad_m40=bad_m10=0; pairs=0
for A in range(16):
    for B in range(16):
        Dints=set(); D40=set(); D10=set()
        for T in GONG2POS.values():
            if T==A or T==B: continue
            D=suan(A,T)-suan(B,T)
            Dints.add(D); D40.add(D%40); D10.add(D%10)
        if not Dints: continue
        pairs+=1
        if len(Dints)>1: bad_int+=1
        if len(D40)>1: bad_m40+=1
        if len(D10)>1: bad_m10+=1
print(f"  (A,B)对={pairs}; 整数差随T变的对={bad_int} (=应>0, 证整数差非恒定)")
print(f"  mod40 随T变的对={bad_m40} (应=0, 证 mod40 不变)")
print(f"  mod10 随T变的对={bad_m10} (应=0, 证 mod10 不变)")

# ---- 3) 五福太乙算例: 开元十二年甲子 积年13331 -> 黄始宫 入宫11年 ----
print("\n=== 3) 卷05 五福算例复现 (开元12年甲子, 积年13331) ===")
jinian=13331; P=225
rw=jinian%P                  # 入周以来年数
gong_quot,ru_gong = divmod(rw,45)
palaces=["黄秘(乾)","黄始(艮)","黄室(巽)","黄庭(坤)","黄中(中)"]  # 命起乾艮巽坤中
loc=palaces[gong_quot%5]
print(f"  13331 mod 225 = {rw} (入周); /45 商={gong_quot} 余={ru_gong}")
print(f"  => 宫数(商){gong_quot} 起乾序 -> {loc}; 入宫第 {ru_gong+1 if ru_gong==0 else ru_gong} 年 (余{ru_gong})")
print(f"  原典: 开元12年甲子...黄始宫...入宫第十一年  -> 核对: {'✅一致' if loc.startswith('黄始') and ru_gong==11 else '❌'}")
print(f"  注: 五福用 13331 为基准(第三套积年), 既非1937281亦非1561 -> 印证各神将基准独立")
