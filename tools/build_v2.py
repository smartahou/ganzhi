# -*- coding: utf-8 -*-
import json,hashlib,copy
XL={'天':'乾','泽':'兑','火':'离','雷':'震','风':'巽','水':'坎','山':'艮','地':'坤'}
TRI_B={(1,1,1):'乾',(1,1,0):'兑',(1,0,1):'离',(1,0,0):'震',(0,1,1):'巽',(0,1,0):'坎',(0,0,1):'艮',(0,0,0):'坤'}
BITS_TR={'乾':(1,1,1),'兑':(1,1,0),'离':(1,0,1),'震':(1,0,0),'巽':(0,1,1),'坎':(0,1,0),'艮':(0,0,1),'坤':(0,0,0)}
def name2bits(nm):
    if not nm or nm=='-': return None
    if '为' in nm: up=low=nm[0]
    else: up=XL.get(nm[0]); low=XL.get(nm[1])
    if not up or not low: return None
    lb=BITS_TR[low]; ub=BITS_TR[up]; return (lb[0],lb[1],lb[2],ub[0],ub[1],ub[2])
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
GAN="甲乙丙丁戊己庚辛壬癸"; ZHI12="子丑寅卯辰巳午未申酉戌亥"
def xunkong(day):
    if not day: return None,'无日辰'
    ds=day.replace('日','')
    if len(ds)<2: return None,'字段过短'
    g=ds[0]
    if g not in GAN: return None,'缺日干'
    gi=GAN.index(g); zi=ZHI12.index(ds[1]); k=next((x for x in range(60) if x%10==gi and x%12==zi),None)
    if k is None: return None,'干支不配'
    s=(k//10)*10; used={(s+j)%12 for j in range(10)}; return [ZHI12[i] for i in range(12) if i not in used],None
def sha(p):
    return hashlib.sha256(open(p,"rb").read()).hexdigest()
ORIG="research/oracle_cases/原典六爻案例库.json"
orig_sha=sha(ORIG)
d=json.load(open(ORIG,encoding="utf-8"))
v2=copy.deepcopy(d)
corrections=[]
for c in v2["cases"]:
    bb=name2bits(c["ben"]); pal,shi,yng=PALMAP.get(bb,("?",None,None))
    # 装卦 audit
    z=zhi(bb) if bb else []
    xk,note=xunkong(c.get("day"))
    c.setdefault("audit",{})
    c["audit"]["装卦"]={"宫":pal,"宫五行":GONG_WU.get(pal),"世":shi,"应":yng,"纳支":z,"旬空":( ''.join(xk)+'空' if xk else ('不可定:'+note if note else '无'))}
    if (c["shi"],c["ying"])!=(shi,yng):
        corrections.append({"id":c["id"],"field":"shi/ying","from":[c["shi"],c["ying"]],"to":[shi,yng],
            "reason":"录入错误：京房装卦与六爻世应标记一致，顶层字段不符"})
        c["shi"],c["ying"]=shi,yng
# 特例标注（不改）
special={
 "ZX-026":"内部矛盾：dong[6]与liuyao上爻动一致，但bian记雷火丰=需动三爻；按liuyao上动变巳火推应为火雷噬嗑。待核原刻本，暂不改。",
 "ZX-029":"五爻liuyao作'妻财巳火'，装卦纳支为酉金·父母；单爻转录异常，待核原刻本，暂不改。",
 "ZX-015":"日辰仅'亥日'缺日干，旬空不可定；不据以判旬空。",
 "ZX-006":"原文'辰日冲动戌土'与日辰戊寅不一致（既标原文异常），不作规则证据。",
}
for c in v2["cases"]:
    if c["id"] in special:
        c["audit"]["待核"]=special[c["id"]]
# ZX-030 dong 录入错误 [3]->[4]（liuyao四爻动＋bian地泽临需动4）
for c in v2["cases"]:
    if c["id"]=="ZX-030":
        corrections.append({"id":"ZX-030","field":"dong","from":c["dong"],"to":[4],"reason":"liuyao四爻动→父母丑土、bian地泽临需动四爻；dong[3]为录入错误"})
        c["dong"]=[4]
v2["meta"]=v2.get("meta",{})
v2["meta"]["version"]="v2-20260616"
v2["meta"]["original_sha256"]=orig_sha
v2["meta"]["corrections"]=corrections
v2["meta"]["audit_tool"]="tools/oracle_audit2.py + build_v2.py (独立装卦：纳甲/京房世应/旬空)"
OUT="research/oracle_cases/原典六爻案例库_v2_20260616.json"
open(OUT,"w",encoding="utf-8").write(json.dumps(v2,ensure_ascii=False,indent=1))
v2_sha=sha(OUT)
print("原始 sha256:",orig_sha)
print("v2   sha256:",v2_sha)
print("订正条数:",len(corrections))
for x in corrections: print("  ",x["id"],x["field"],x["from"],"->",x["to"])
print("待核(未改):",list(special.keys()))
# 订正日志
log={"original_file":ORIG,"original_sha256":orig_sha,"v2_file":OUT,"v2_sha256":v2_sha,
     "corrections":corrections,"pending_check":special}
open("research/oracle_cases/订正日志_v2_20260616.json","w",encoding="utf-8").write(json.dumps(log,ensure_ascii=False,indent=1))
print("saved:",OUT," + 订正日志_v2_20260616.json")
