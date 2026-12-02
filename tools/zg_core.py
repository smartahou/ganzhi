# -*- coding: utf-8 -*-
ELEM={"天":"乾","泽":"兑","火":"离","雷":"震","风":"巽","水":"坎","山":"艮","地":"坤"}
TRI={"乾":(1,1,1),"兑":(1,1,0),"离":(1,0,1),"震":(1,0,0),"巽":(0,1,1),"坎":(0,1,0),"艮":(0,0,1),"坤":(0,0,0)}
TRIREV={v:k for k,v in TRI.items()}
INNER={"乾":("子","寅","辰"),"兑":("巳","卯","丑"),"离":("卯","丑","亥"),"震":("子","寅","辰"),"巽":("丑","亥","酉"),"坎":("寅","辰","午"),"艮":("辰","午","申"),"坤":("未","巳","卯")}
OUTER={"乾":("午","申","戌"),"兑":("亥","酉","未"),"离":("酉","未","巳"),"震":("午","申","戌"),"巽":("未","巳","卯"),"坎":("申","戌","子"),"艮":("戌","子","寅"),"坤":("丑","亥","酉")}
GONGWU={"乾":"金","兑":"金","震":"木","巽":"木","坎":"水","离":"火","艮":"土","坤":"土"}
ZHIWU={"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水"}
SHENG={"木":"火","火":"土","土":"金","金":"水","水":"木"}
KE={"木":"土","土":"水","水":"火","火":"金","金":"木"}
GAN="甲乙丙丁戊己庚辛壬癸"; ZHI="子丑寅卯辰巳午未申酉戌亥"
def name2bits(name):
    if "为" in name:
        t=name.split("为")[0]; return TRI[t]+TRI[t]
    e=[c for c in name if c in ELEM]; return TRI[ELEM[e[1]]]+TRI[ELEM[e[0]]]
def flip(bits,idx):
    l=list(bits)
    for i in idx: l[i]^=1
    return tuple(l)
def palace_gen(pb):
    seq=[("本宫",[],6),("一世",[0],1),("二世",[0,1],2),("三世",[0,1,2],3),("四世",[0,1,2,3],4),("五世",[0,1,2,3,4],5),("游魂",[0,1,2,4],4),("归魂",[4],3)]
    return [(lbl,flip(pb,idx),shi,((shi+2)%6)+1) for lbl,idx,shi in seq]
BITSGONG={}
for g in TRI:
    for lbl,b,shi,ying in palace_gen(TRI[g]+TRI[g]): BITSGONG[b]=(g,shi,ying,lbl)
def liuqin(y,g):
    if y==g: return "兄弟"
    if SHENG[y]==g: return "父母"
    if SHENG[g]==y: return "子孙"
    if KE[y]==g: return "官鬼"
    if KE[g]==y: return "妻财"
    return "?"
def xunkong(day):
    ds=''.join(ch for ch in day if ch in GAN or ch in ZHI)
    if len(ds)<2 or ds[0] not in GAN or ds[1] not in ZHI: return None
    g=GAN.index(ds[0]); z=ZHI.index(ds[1]); p=next((c for c in range(60) if c%10==g and c%12==z),None)
    if p is None: return None
    z0=(p-g)%12; return ZHI[(z0+10)%12]+ZHI[(z0+11)%12]+"空"
def zhuang(ben):
    bits=name2bits(ben); low=TRIREV[bits[0:3]]; up=TRIREV[bits[3:6]]
    gong,shi,ying,lbl=BITSGONG[bits]; gwu=GONGWU[gong]
    zhi=list(INNER[low])+list(OUTER[up]); lq=[liuqin(ZHIWU[z],gwu) for z in zhi]
    return dict(bits=bits,low=low,up=up,gong=gong,gwu=gwu,shi=shi,ying=ying,lbl=lbl,zhi=zhi,lq=lq)
