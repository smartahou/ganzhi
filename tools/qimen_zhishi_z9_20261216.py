# -*- coding: utf-8 -*-
"""奇门 值使落宫 订正 · 2026-12-16
据《遁甲演义》原文：
  卷「直符/直使」：直使 = 旬首宫本位门；
  「假如阳遁一局…如乙丑时，看上格子内蓬星在九，休门在二宫」⇒ 值使自直符宫 九宫顺数。
故 stepA(值使落宫) = 九宫(Z9)顺行(阳)/逆行(阴) i 步，中5寄坤2；
stepB(八门转布) = 值使门落宫后，八门沿八宫环 RING 按 CYC=[休生伤杜景死惊开] 刚体转布。
这与旧 door_state 用 Z8 rot(H,±i) 不同。重检门类是否随局变。
"""
import os, json
from collections import Counter
RING=[1,8,3,4,9,2,7,6]; RIDX={p:i for i,p in enumerate(RING)}
FLY={i:(i%9)+1 for i in range(1,10)}; INV={v:k for k,v in FLY.items()}
SEQ=list("戊己庚辛壬癸丁丙乙")
DOOR={1:"休",2:"死",3:"伤",4:"杜",6:"开",7:"惊",8:"生",9:"景"}
PAL={"水":1,"土":2,"木":3,"火":1}  # unused
PAL_ELEM={1:"水",2:"土",3:"木",4:"木",5:"土",6:"金",7:"金",8:"土",9:"火"}
DOOR_ELEM={1:"水",2:"土",3:"木",4:"木",6:"金",7:"金",8:"土",9:"景"[0] and "火"}
DOOR_ELEM={1:"水",2:"土",3:"木",4:"木",6:"金",7:"金",8:"土",9:"火"}
ELEM={"木":0,"火":1,"土":2,"金":3,"水":4}
STEMS=list("甲乙丙丁戊己庚辛壬癸")
XUN=[("甲子","戊"),("甲戌","己"),("甲申","庚"),("甲午","辛"),("甲辰","壬"),("甲寅","癸")]
def ke(a,b): return (ELEM[b]-ELEM[a])%5==2
def layout(dun,ju):
    pos={}; p=ju
    for s in SEQ:
        pos[s]=p; p=FLY[p] if dun=="阳" else INV[p]
    return pos
LAY={(d,j):layout(d,j) for d in ("阳","阴") for j in range(1,10)}
def z9step(H,i,dirn):
    """九宫顺(+)/逆(-) i 步; 返回落宫(1..9), 含中5."""
    x=(H-1)+dirn*i
    return (x%9)+1
CYC=[DOOR[RING[k]] for k in range(8)]
def door_layout(M,Pf):
    if Pf==5: Pf=2          # 值使中宫寄坤2
    jm=CYC.index(M); kf=RIDX[Pf]
    return {RING[k]:CYC[(k-kf+jm)%8] for k in range(8)}
def menpo(pd):
    return tuple(sorted((d,p) for p,d in pd.items()
             if ke(DOOR_ELEM[[pp for pp,dd in DOOR.items() if dd==d][0]],PAL_ELEM[p])))
def door_state(pos,yi,i,dirn):
    H=pos[yi]
    Heff=H if H!=5 else 2   # 旬首若在5, 直符宫寄坤2
    M=DOOR[Heff]
    rawPf=z9step(Heff,i,dirn)   # 九宫步
    Pf=rawPf if rawPf!=5 else 2
    pd=door_layout(M,Pf)
    rot=(RIDX[Pf]-CYC.index(M))%8
    return {"H":H,"M":M,"Pf":Pf,"rawPf":rawPf,"menpo":menpo(pd),
            "door_fuyin":rot==0,"door_fanyin":rot==4,"rot":rot}

# 诊断: 阳遁1/2/3局 甲子旬 乙丑时(i=1)
print("=== 诊断 甲子旬乙丑时(i=1) 阳遁诸局 值使落宫/门迫 ===")
for ju in range(1,10):
    pos=LAY[("阳",ju)]; ds=door_state(pos,"戊",1,+1)
    print(f" 阳遁{ju}局: 直符宫={ds['H']} 值使门={ds['M']} 落宫={ds['Pf']} 门迫={ds['menpo']} rot={ds['rot']}")

# 全枚举: 逐(遁,旬,i)比较9局, 门迫/门伏吟/门反吟 是否随局变
res={}
for nm,force in [("阳顺阴逆",None),("皆顺+",+1)]:
    vary_mp=vary_fu=vary_fan=0; cells=0; ex=[]
    for dun in ("阳","阴"):
        dirn=force if force else (1 if dun=="阳" else -1)
        for xnm,yi in XUN:
            for i in range(10):
                ms=[];fus=[];fans=[]
                for ju in range(1,10):
                    ds=door_state(LAY[(dun,ju)],yi,i,dirn)
                    ms.append(ds["menpo"]);fus.append(ds["door_fuyin"]);fans.append(ds["door_fanyin"])
                cells+=1
                if len(set(ms))>1:
                    vary_mp+=1
                    if len(ex)<4: ex.append({"dun":dun,"xun":xnm,"i":i,
                        "by_ju":[(ju,"".join(f"{d}{p}" for d,p in door_state(LAY[(dun,ju)],yi,i,dirn)["menpo"])) for ju in range(1,10)]})
                if len(set(fus))>1: vary_fu+=1
                if len(set(fans))>1: vary_fan+=1
    res[nm]={"cells":cells,"menpo_varies":vary_mp,"fuyin_varies":vary_fu,"fanyin_varies":vary_fan,"examples":ex}

# 对照旧 door_k=i 模型(八宫环步): 门迫是否=旧
def old_menpo(i,dirn):
    pd={}
    for p in DOOR:
        q=p
        for _ in range((dirn*i)%8): q=RING[(RIDX[q]+1)%8]
        pd[q]=DOOR[p]
    return menpo(pd)
diff_old=0;tot=0
for dun in ("阳","阴"):
    dirn=1 if dun=="阳" else -1
    for xnm,yi in XUN:
        for i in range(10):
            for ju in range(1,10):
                ds=door_state(LAY[(dun,ju)],yi,i,dirn)
                tot+=1
                if ds["menpo"]!=old_menpo(i,dirn): diff_old+=1

payload={"meta":{"date":"2026-12-16","scope":"值使落宫=九宫Z9步; 八门Z8刚体转布; 重检门类局依赖",
                 "source":"遁甲演义 卷 直符直使+乙丑时例(蓬在九休在二)"},
         "diagnostic_yang_ziyichou":[{ "ju":ju,"H":door_state(LAY[("阳",ju)],"戊",1,1)["H"],
             "M":door_state(LAY[("阳",ju)],"戊",1,1)["M"],
             "Pf":door_state(LAY[("阳",ju)],"戊",1,1)["Pf"],
             "menpo":"".join(f"{d}{p}" for d,p in door_state(LAY[("阳",ju)],"戊",1,1)["menpo"])}
             for ju in range(1,10)],
         "vary_over_ju":res,
         "new_vs_old_door_k_i":{"states":tot,"menpo_differs":diff_old}}
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"research","qimen_zhishi_z9_20261216.json")
json.dump(payload,open(OUT,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("\n=== 门类随局变(逐(遁,旬,i)比较9局) ===")
for k,v in res.items():
    print(k,"cells",v["cells"],"门迫随局变",v["menpo_varies"],"门伏吟随局变",v["fuyin_varies"],"门反吟随局变",v["fanyin_varies"])
    for e in v["examples"][:3]:
        print("   例",e["dun"],e["xun"],"i=",e["i"],e["by_ju"])
print("\n新模型 vs 旧door_k=i: 门迫不同",diff_old,"/",tot)
print("wrote",OUT)
