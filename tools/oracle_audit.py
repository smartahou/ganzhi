# -*- coding: utf-8 -*-
import json
XL={'天':'乾','泽':'兑','火':'离','雷':'震','风':'巽','水':'坎','山':'艮','地':'坤'}
GN={'乾':'乾','坤':'坤','坎':'坎','离':'离','震':'震','艮':'艮','巽':'巽','兑':'兑'}
TRI_B={(1,1,1):'乾',(1,1,0):'兑',(1,0,1):'离',(1,0,0):'震',(0,1,1):'巽',(0,1,0):'坎',(0,0,1):'艮',(0,0,0):'坤'}
BITS_TR={'乾':(1,1,1),'兑':(1,1,0),'离':(1,0,1),'震':(1,0,0),'巽':(0,1,1),'坎':(0,1,0),'艮':(0,0,1),'坤':(0,0,0)}
def name2bits(nm):
    if '为' in nm:
        t=nm[0]; low=up=t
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
ZW={'子':'水','丑':'土','寅':'木','卯':'木','辰':'土','巳':'火','午':'火','未':'土','申':'金','酉':'金','戌':'土','亥':'水'}
SHENG={'木':'火','火':'土','土':'金','金':'水','水':'木'}; KE={'木':'土','土':'水','水':'火','火':'金','金':'木'}
def liuqin(yw,gw):
    if yw==gw: return '兄弟'
    if SHENG[yw]==gw: return '父母'
    if SHENG[gw]==yw: return '子孙'
    if KE[yw]==gw: return '官鬼'
    if KE[gw]==yw: return '妻财'
    return '?'
GAN="甲乙丙丁戊己庚辛壬癸"; ZHI12="子丑寅卯辰巳午未申酉戌亥"
def xunkong(day):
    if not day: return None,None
    ds=day.replace('日','')
    if len(ds)<2: return None,None
    g=ds[0]; z=ds[1]
    if g not in GAN or z not in ZHI12: return None,'缺日干' if g not in GAN else '缺日支'
    gi=GAN.index(g); zi=ZHI12.index(z)
    k=next((x for x in range(60) if x%10==gi and x%12==zi),None)
    if k is None: return None,'干支不配'
    s=(k//10)*10; used={(s+j)%12 for j in range(10)}; miss=[ZHI12[i] for i in range(12) if i not in used]
    return miss,None
CN=["初","二","三","四","五","上"]
d=json.load(open("research/oracle_cases/原典六爻案例库.json",encoding="utf-8"))
cases=d["cases"]
print("cases:",len(cases))
flag7={"ZX-008","ZX-014","ZX-015","ZX-021","ZX-023","ZX-027","ZX-029"}
print("\nid | ben | 装卦世应 | 顶层shi/ying | 六爻世应 | 一致? | 六亲错 | 纳支错 | 变卦? | 旬空")
for c in cases:
    bb=name2bits(c["ben"]); 
    if bb is None: print(c["id"],"ben解析失败",c["ben"]); continue
    pal,shi,yng=PALMAP.get(bb,("?",None,None))
    gw=GONG_WU.get(pal,'?')
    exp_z=zhi(bb)
    # liuyao parse
    ly=c["liuyao"]; ly_shi=None; ly_ying=None; liu_bad=0; zhi_bad=0
    for i,row in enumerate(ly):
        parts=row.split('|'); lq=parts[1]; mark=parts[2] if len(parts)>2 else '-'
        if len(lq)>=3:
            qin=lq[:2]; branch=lq[2]
        else:
            continue
        if branch not in ZHI12: continue
        if branch!=exp_z[i]: zhi_bad+=1
        expq=liuqin(ZW.get(branch,'?'),gw)
        if qin!=expq: liu_bad+=1
        if '世' in mark: ly_shi=i+1
        if '应' in mark: ly_ying=i+1
    top=(c["shi"],c["ying"])
    ok=(top==(shi,yng))
    lyok=(ly_shi==shi and ly_ying==yng)
    # 变卦 check
    bian=c.get("bian"); dong=c.get("dong") or []
    bian_ok="?"
    if bian and bian!="-":
        bbits=flip(bb,[int(x)-1 for x in dong]); 
        bian_ok = (name2bits(bian)==bbits)
    xk,note=xunkong(c.get("day"))
    mark='OK' if ok else ('FLAG(顶层≠装卦)' if c["id"] in flag7 or not ok else '')
    print("%s | %s | 世%d应%d(宫%s) | %s,%s | 世%s应%s | top:%s | 六亲错%d | 纳支错%d | 变%s | %s"%( 
       c["id"],c["ben"],shi,yng,pal,c["shi"],c["ying"],ly_shi,ly_ying,'✓' if ok else '✗', liu_bad,zhi_bad,bian_ok, (''.join(xk)+'空' if xk else ('不可定:'+note if note else '无日'))))
