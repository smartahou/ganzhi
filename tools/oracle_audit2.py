# -*- coding: utf-8 -*-
import json
XL={'天':'乾','泽':'兑','火':'离','雷':'震','风':'巽','水':'坎','山':'艮','地':'坤'}
TRI_B={(1,1,1):'乾',(1,1,0):'兑',(1,0,1):'离',(1,0,0):'震',(0,1,1):'巽',(0,1,0):'坎',(0,0,1):'艮',(0,0,0):'坤'}
BITS_TR={'乾':(1,1,1),'兑':(1,1,0),'离':(1,0,1),'震':(1,0,0),'巽':(0,1,1),'坎':(0,1,0),'艮':(0,0,1),'坤':(0,0,0)}
def name2bits(nm):
    if not nm or nm=='-': return None
    if '为' in nm:
        t=nm[0]; up=low=t
    else:
        up=XL.get(nm[0]); low=XL.get(nm[1])
        if not up or not low: return None
    lb=BITS_TR[low]; ub=BITS_TR[up]
    return (lb[0],lb[1],lb[2],ub[0],ub[1],ub[2])
INNER={'乾':('子','寅','辰'),'兑':('巳','卯','丑'),'离':('卯','丑','亥'),'震':('子','寅','辰'),'巽':('丑','亥','酉'),'坎':('寅','辰','午'),'艮':('辰','午','申'),'坤':('未','巳','卯')}
OUTER={'乾':('午','申','戌'),'兑':('亥','酉','未'),'离':('酉','未','巳'),'震':('午','申','戌'),'巽':('未','巳','卯'),'坎':('申','戌','子'),'艮':('戌','子','寅'),'坤':('丑','亥','酉')}
def zhi(bits):
    lo=TRI_B[(bits[0],bits[1],bits[2])]; up=TRI_B[(bits[3],bits[4],bits[5])]
    return list(INNER[lo])+list(OUTER[up])
PURE={'乾':(1,1,1,1,1,1),'坤':(0,0,0,0,0,0),'震':(1,0,0,1,0,0),'巽':(0,1,1,0,1,1),'坎':(0,1,0,0,1,0),'离':(1,0,1,1,0,1),'艮':(0,0,1,0,0,1),'兑':(1,1,0,1,1,0)}
def flip(b,idx):
    l=list(b)
    for i in idx: l[i]^=1
    return tuple(l)
def palgen(pb):
    out=[]
    def add(lbl,idx,shi): out.append((lbl,flip(pb,idx),shi,((shi+2)%6)+1))
    add("本宫",[],6);add("一世",[0],1);add("二世",[0,1],2);add("三世",[0,1,2],3);add("四世",[0,1,2,3],4);add("五世",[0,1,2,3,4],5);add("游魂",[0,1,2,4],4);add("归魂",[4],3)
    return out
PALMAP={}
for pg,pb in PURE.items():
    for lbl,b,shi,ying in palgen(pb): PALMAP[b]=(pg,shi,ying)
GONG_WU={'乾':'金','兑':'金','离':'火','震':'木','巽':'木','坎':'水','艮':'土','坤':'土'}
ZHI12="子丑寅卯辰巳午未申酉戌亥"; GAN="甲乙丙丁戊己庚辛壬癸"
def xunkong(day):
    if not day: return None,'无日辰'
    ds=day.replace('日','')
    z=ds[1] if len(ds)>=2 else None
    if len(ds)<2: return None,'字段过短'
    g=ds[0]
    if g not in GAN: return None,'缺日干(仅%s)'%(''.join(c for c in ds if c in ZHI12))
    gi=GAN.index(g); zi=ZHI12.index(z)
    k=next((x for x in range(60) if x%10==gi and x%12==zi),None)
    if k is None: return None,'干支不配'
    s=(k//10)*10; used={(s+j)%12 for j in range(10)}; miss=[ZHI12[i] for i in range(12) if i not in used]
    return miss,None
d=json.load(open("research/oracle_cases/原典六爻案例库.json",encoding="utf-8"))
cases=d["cases"]
print("id | 装卦世应 | 顶层 | 六爻标记世应 | 动爻(liuyao) | dong字段 | 变卦记 | 变卦按liuyao动 | 日辰 | 旬空")
for c in cases:
    bb=name2bits(c["ben"]); pal,shi,yng=PALMAP.get(bb,("?",None,None))
    ly=c["liuyao"]; mark_shi=mark_ying=None; dong_ly=[]
    for i,row in enumerate(ly):
        parts=row.split('|'); mark=parts[3] if len(parts)>3 else parts[-1]
        mid=parts[2] if len(parts)>2 else '-'
        if '世' in mid: mark_shi=i+1
        if '应' in mid: mark_ying=i+1
        if '动' in mark: dong_ly.append(i+1)
    # bian from liuyao动
    bian_ly = flip(bb,[x-1 for x in dong_ly]) if (dong_ly and bb) else None
    bian_nm=c.get("bian"); bian_bits=name2bits(bian_nm)
    match_bian="变True" if bian_ly==bian_bits else "变FALSE"
    xk,note=xunkong(c.get("day"))
    print("%s | 世%d应%d | %s,%s | 世%s应%s | %s | %s | %s | %s | %s | %s"%(
        c["id"],shi,yng,c["shi"],c["ying"],mark_shi,mark_ying,dong_ly,c.get("dong"),
        bian_nm,match_bian,c.get("day"), (''.join(xk)+'空' if xk else ('不可定:'+note if note else '无'))))
