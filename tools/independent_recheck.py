# -*- coding: utf-8 -*-
from itertools import combinations
Z="子丑寅卯辰巳午未申酉戌亥"
P={c:i for i,c in enumerate(Z)}
TRIG={(1,1,1):"乾",(1,1,0):"兑",(1,0,1):"离",(1,0,0):"震",(0,1,1):"巽",(0,1,0):"坎",(0,0,1):"艮",(0,0,0):"坤"}
INNER={"乾":("子","寅","辰"),"兑":("巳","卯","丑"),"离":("卯","丑","亥"),"震":("子","寅","辰"),"巽":("丑","亥","酉"),"坎":("寅","辰","午"),"艮":("辰","午","申"),"坤":("未","巳","卯")}
OUTER={"乾":("午","申","戌"),"兑":("亥","酉","未"),"离":("酉","未","巳"),"震":("午","申","戌"),"巽":("未","巳","卯"),"坎":("申","戌","子"),"艮":("戌","子","寅"),"坤":("丑","亥","酉")}
CHONG={frozenset(p) for p in [("子","午"),("丑","未"),("寅","申"),("卯","酉"),("辰","戌"),("巳","亥")]}
HE={frozenset(p) for p in [("子","丑"),("寅","亥"),("卯","戌"),("辰","酉"),("巳","申"),("午","未")]}
def hz(bits):
    lo=TRIG[(bits[0],bits[1],bits[2])]; up=TRIG[(bits[3],bits[4],bits[5])]
    return list(INNER[lo])+list(OUTER[up])
def cat(bits):
    z=hz(bits); pr=[frozenset((z[0],z[3])),frozenset((z[1],z[4])),frozenset((z[2],z[5]))]
    if all(p in CHONG for p in pr): return "冲"
    if all(p in HE for p in pr): return "合"
    return "普"
def hb(n): return tuple((n>>i)&1 for i in range(6))
def flip(bits,S):
    l=list(bits)
    for i in S: l[i]^=1
    return tuple(l)
def sigs(kmax):
    subs=[S for r in range(0,kmax+1) for S in combinations(range(6),r)]
    subs.sort()
    sig={}
    for n in range(64):
        b=hb(n); sig[n]=tuple(cat(flip(b,S)) for S in subs)
    return len(set(sig.values()))
print("== 最小状态(按变盘结构类别[冲/合/普]列签名, 至多k爻动) ==")
for k in [0,1,2,3]:
    print(f"  至多{k}爻动: 可并合后的初态类数 = {sigs(k)}   (v0.2称 3/31/59/64)")
# ---- Z12 模律 ----
print("\n== Z12 冲/合/害/三合 的模结构(独立核验) ==")
def chk(pred,name):
    ok=all(any(pred(a,b) for b in range(12) if b!=a) for a in range(12))
    # 更严: 每a唯一b且互逆
    pairs=[]
    good=True
    for a in range(12):
        bs=[b for b in range(12) if b!=a and pred(a,b)]
        if len(bs)!=1: good=False
        else: pairs.append((a,bs[0]))
    inv=all(pred(b,a) for a,b in pairs)
    print(f"  {name}: 每支唯一配对且互逆={good and inv}")
chk(lambda a,b:(b-a)%12==6,"六冲 b-a≡6")
chk(lambda a,b:(a+b)%12==1,"六合 a+b≡1")
chk(lambda a,b:(a+b)%12==7,"六害 a+b≡7")
print("  三合 = Z12 模4 陪集:")
for r,name in [(0,"水"),(1,"金"),(2,"火"),(3,"木")]:
    grp=[Z[i] for i in range(12) if i%4==r]; print(f"    余{r}: {''.join(grp)} 局{name}  仲(旺神)={grp[0]}")
# ---- 三合 2/13/16 复算 ----
print("\n== 三合补支 最小状态(两支虚一+四种已齐, 16初态) ==")
groups=[[0,4,8],[1,5,9],[2,6,10],[3,7,11]]
states=[]
for gi,g in enumerate(groups):
    for pair in combinations(g,2): states.append(("虚一",gi,frozenset(pair)))  # 12
    states.append(("已齐",gi,frozenset(g)))  # 4
print("  初态总数=",len(states),"(12虚一+4已齐)")
def q_now(s): return 1 if s[0]=="已齐" else 0
def q_fill(s):
    if s[0]=="已齐": return "已齐"
    miss=[x for x in groups[s[1]] if x not in s[2]][0]
    return ("补成",miss)  # 唯一成功, identity=missing支
def q_ju(s): return s[1]
for qn,qf in [("只问现齐否",q_now),("逐支试补是否齐",q_fill),("再问局行",q_ju)]:
    classes=len(set(qf(s) for s in states))
    print(f"    {qn}: 最少状态数={classes}")
# 注意 逐支试补须并报'是否可补'与补后是否成=以(可补?miss)为签名; 局行=组号
# 组合签名版(今齐/试补/局行)以验证递增
def full(s): return (q_now(s), (("已齐") if s[0]=="已齐" else ("补"+str([x for x in groups[s[1]] if x not in s[2]][0]))), q_ju(s))
print("    (今齐+试补+局行)三类合成的签名类数=",len(set(full(s) for s in states)),"(v0.2: 2/13/16 分层)")
# ---- 六壬两传空 独立复核 ----
print("\n== 六壬两传空 独立复核(旬空+坐支) ==")
JIGAN={"甲":"寅","乙":"辰","丙":"巳","丁":"未","戊":"巳","己":"未","庚":"申","辛":"戌","壬":"亥","癸":"丑"}
STEM="甲乙丙丁戊己庚辛壬癸"
def xunkong(day):
    s=STEM.index(day[0]); b=P[day[1]]
    for n in range(60):
        if n%10==s and n%12==b: break
    xunshou=n-(n%10); sb=xunshou%12  # 旬首支
    kong={Z[(sb+10)%12],Z[(sb+11)%12]}
    return kong, Z[sb]+"旬"
cases=[("丙子","丑",["申","辰","子"],"初中空:初申旬空/中辰坐申而空"),
       ("丙寅","丑",["戌","午","寅"],"中午坐空"),
       ("甲子","巳",["申","亥","寅"],"中亥旬空/末寅坐亥"),
       ("乙酉","申",["申","子","辰"],"水局生乙木,丑合子,无旬空")]
for day,ganshang,tan,note in cases:
    kong,xun=xunkong(day)
    ji=P[JIGAN[day[0]]]; gs=P[ganshang]; shift=(gs-ji)%12
    zuo=[Z[(P[t]-shift)%12] for t in tan]
    tags=[]
    for i,t in enumerate(tan):
        a="旬空" if t in kong else ""
        b="坐空" if zuo[i] in kong else ""
        tags.append((t,zuo[i],a+b or "-"))
    print(f"  {day}(寄{day[0]}→{JIGAN[day[0]]},干上{ganshang},盘差{shift},{xun}空{''.join(sorted(kong))}): {note}")
    for t,z,tag in tags: print(f"      传{t} 坐{z}  {tag}")
# ---- P1 用神变换 ----
print("\n== P1 用神变换(同卦异用神→六亲格局不同) ==")
ZHIWU={"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水"}
SH={"木":"火","火":"土","土":"金","金":"水","水":"木"}; KE={"木":"土","土":"水","水":"火","火":"金","金":"木"}
def lq(yao,ys):
    if yao==ys:return"兄弟"
    if SH[yao]==ys:return"父母"
    if SH[ys]==yao:return"子孙"
    if KE[yao]==ys:return"官鬼"
    if KE[ys]==yao:return"妻财"
qian=hz(hb(63))  # 乾为天
for ys in ["金","水","木"]:
    labs=[lq(ZHIWU[z],ys) for z in qian]
    print(f"  用神={ys}: "+" ".join(f"{z}:{l}" for z,l in zip(qian,labs)))
# ---- P2 旺衰随季 ----
print("\n== P2 旺衰随月令(同用神金, 四季异) ==")
def ws(x,m):
    if x==m:return"旺"
    if SH[m]==x:return"相"
    if SH[x]==m:return"休"
    if KE[x]==m:return"囚"
    return"死"
for m,se in [("木","春"),("火","夏"),("金","秋"),("水","冬")]:
    print(f"  {se}({m}): 金->{ws('金',m)}")
