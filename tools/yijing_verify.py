# -*- coding: utf-8 -*-
# 独立复核：自行实现纳甲纳支（据卜筮通行的纳甲歌规则，非Codex底稿），枚举64卦，核冲合互变状态数。
from itertools import product
ZHI=["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]
CHONG={frozenset(p) for p in [("子","午"),("丑","未"),("寅","申"),("卯","酉"),("辰","戌"),("巳","亥")]}
HE={frozenset(p) for p in [("子","丑"),("寅","亥"),("卯","戌"),("辰","酉"),("巳","申"),("午","未")]}
# 三爻(bottom,mid,top) 1=阳 0=阴
TRIG={(1,1,1):"乾",(1,1,0):"兑",(1,0,1):"离",(1,0,0):"震",(0,1,1):"巽",(0,1,0):"坎",(0,0,1):"艮",(0,0,0):"坤"}
# 纳支：内(下三爻 初二三)与外(上三爻 四五六) 各地支
INNER={"乾":("子","寅","辰"),"兑":("巳","卯","丑"),"离":("卯","丑","亥"),"震":("子","寅","辰"),
       "巽":("丑","亥","酉"),"坎":("寅","辰","午"),"艮":("辰","午","申"),"坤":("未","巳","卯")}
OUTER={"乾":("午","申","戌"),"兑":("亥","酉","未"),"离":("酉","未","巳"),"震":("午","申","戌"),
       "巽":("未","巳","卯"),"坎":("申","戌","子"),"艮":("戌","子","寅"),"坤":("丑","亥","酉")}
def hexbits(n): return tuple((n>>i)&1 for i in range(6))  # bit0=初爻
def hz(bits):
    low=TRIG[(bits[0],bits[1],bits[2])]; up=TRIG[(bits[3],bits[4],bits[5])]
    zhi=list(INNER[low])+list(OUTER[up])
    return low,up,zhi
names={}
def gname(low,up):
    # 仅用于展示（上卦在前）
    return up+"上"+low+"下"
chong=[]; he=[]; both=[]
for n in range(64):
    b=hexbits(n); low,up,zhi=hz(b)
    pairs=[frozenset((zhi[0],zhi[3])),frozenset((zhi[1],zhi[4])),frozenset((zhi[2],zhi[5]))]
    isc=all(p in CHONG for p in pairs); ish=all(p in HE for p in pairs)
    if isc: chong.append((low,up,b,zhi))
    if ish: he.append((low,up,b,zhi))
print("64卦枚举 OK: 共",64)
print("\n六冲卦(初四/二五/三六 三对皆冲) 数=",len(chong))
for low,up,b,zhi in chong: print("  ",up+"上"+low+"下"," ".join(zhi))
print("\n六合卦(三对皆合) 数=",len(he))
for low,up,b,zhi in he: print("  ",up+"上"+low+"下"," ".join(zhi))
# 互卦: 下互=爻2,3,4 上互=爻3,4,5
def hugua(bits):
    lo=TRIG[(bits[1],bits[2],bits[3])]; up=TRIG[(bits[2],bits[3],bits[4])]
    return lo,up
# 大壮(上震下乾)= 下乾111 上震(1,0,0) => bits初..上 = 1,1,1,1,0,0
dz=(1,1,1,1,0,0)
# 巽(上巽下巽)= 巽(0,1,1)上下 => 0,1,1,0,1,1
xun=(0,1,1,0,1,1)
print("\n大壮 bits(初->上)=",dz, " 纳支=",hz(dz))
print("巽   bits(初->上)=",xun," 纳支=",hz(xun))
moving=[i+1 for i in range(6) if dz[i]!=xun[i]]
print("大壮之巽 动爻(爻位)=",moving," 动爻数=",len(moving))
low1,up1,zhi1=hz(dz); low2,up2,zhi2=hz(xun)
print("局部(各爻纳支 大壮->巽):")
CN=["初","二","三","四","五","上"]
for i in range(6):
    tag="动" if (i+1) in moving else "静"
    print("  %s爻 %s(%s) -> %s(%s) [%s]"%(CN[i],zhi1[i],tag if False else "本",zhi2[i],"变" if (i+1) in moving else "静",tag))
print("整体: 卦(本)=震上乾下 大壮 ; 卦(变)=巽上巽下 巽 ; 下卦乾->巽, 上卦震->巽")
print("互卦(大壮):",hugua(dz),"  互卦(巽):",hugua(xun))
# 状态数
print("\n状态数(数学派生):")
print("  静卦状态 = 2^6 =",2**6)
print("  含动/静的卦变状态 = 64 本卦 × 2^6 动爻子集 =",64*64,"= 12 bit")
print("  六冲卦", len(chong), " 六合卦", len(he), " 既冲又合(交集)=", len(set(t[1]+t[0] for t in chong)&set(t[1]+t[0] for t in he)))
