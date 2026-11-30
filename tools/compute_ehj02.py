# -*- coding: utf-8 -*-
"""E-HJ02：王植第188运咸(304–663)逐年卦触发 × 明确强制中枢更替 的完整样本检验。
一次性研究，不改主库。年卦算法据 codex-research/15、25 反推并以下列样例校验。
"""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)

# 六十四卦值：初爻为最高位, 阳=1。由下卦(初二三)+上卦(四五上)拼成。
TRI={"乾":0b111,"坤":0b000,"震":0b100,"巽":0b011,"坎":0b010,"离":0b101,"艮":0b001,"兑":0b110}
def gv(lower,upper): return (TRI[lower]<<3)|TRI[upper]
NAMES={}
for lo in TRI:
    for up in TRI:
        NAMES[gv(lo,up)]=lo+up
# 圆图：值序列 32..63 再 31..0, 剔除 乾63/坤0/坎18/离45
full=list(range(32,64))+list(range(31,-1,-1))
REMOVE={63,0,18,45}
L=[v for v in full if v not in REMOVE]
assert len(L)==60
IDX={v:i for i,v in enumerate(L)}
# 十二象触发值
TRIG_G={"泰":gv("乾","坤"),"否":gv("坤","乾"),"既济":gv("坎","离"),"未济":gv("离","坎"),
        "震":gv("震","震"),"艮":gv("艮","艮"),"兑":gv("兑","兑"),"巽":gv("巽","巽"),
        "颐":gv("震","艮"),"中孚":gv("兑","巽"),"大过":gv("巽","兑"),"小过":gv("艮","震")}
TRIG_VALUES=set(TRIG_G.values())
V2G={v:k for k,v in TRIG_G.items()}
# 组卦（下,上）与起始年
GROUPS=[("革","离","兑",304),("大过","巽","兑",364),("萃","坤","兑",424),
        ("蹇","艮","坎",484),("小过","艮","震",544),("遁","艮","乾",604)]
def year_gua(y):
    for (nm,lo,up,start) in GROUPS:
        if start<=y<start+60:
            c0=IDX[gv(lo,up)]; off=y-start
            v=L[(c0+off)%60]
            return v,NAMES[v],(v in TRIG_VALUES)
    return None
# 校验样例（值）
CHK={304:gv("离","兑"),311:gv("兑","离"),316:gv("乾","坎"),439:gv("离","艮"),
     528:gv("巽","巽"),576:gv("兑","离"),577:gv("兑","兑")}
bad=[(y,year_gua(y)[0],exp) for y,exp in CHK.items() if year_gua(y)[0]!=exp]
assert not bad, ("样例校验失败",bad)

# 触发年
trig=[y for y in range(304,664) if year_gua(y)[2]]
print("触发年数:",len(trig),"(应=72)")
print("前12:",trig[:12])

# 明确强制中枢更替事件年（304–663，收录中原与南北朝主要政权；人工编码，标证据）
EVENTS=[
 (311,"西晋怀帝被俘(刘曜王弥入洛)","被俘/武装","明确"),
 (316,"西晋愍帝出降,西晋亡","武装终止","明确"),
 (371,"东晋桓温废海西公","废","明确"),
 (403,"桓玄篡晋(废安帝)","逼禅/废","明确"),
 (420,"晋恭帝禅刘裕,东晋亡","逼禅","明确"),
 (424,"宋少帝被废杀(徐羡之等)","废/弑","明确"),
 (453,"刘劭弑宋文帝","弑","明确"),
 (465,"宋前废帝被弑","弑","明确"),
 (477,"宋后废帝被弑(萧道成等)","弑","明确"),
 (479,"宋顺帝禅齐,宋亡","逼禅","明确"),
 (494,"齐萧鸾废郁林王/海陵王","废","明确"),
 (502,"齐和帝禅梁,齐亡","逼禅","明确"),
 (528,"北魏河阴之变(沉胡太后幼主,立孝庄)","弑","明确"),
 (532,"北魏高欢废节闵帝","废","较明确"),
 (534,"北魏孝武西奔,东西分裂","散/逼","明确"),
 (549,"梁武帝死于侯景之乱","武装/困死","明确"),
 (551,"侯景篡梁(废简文)","逼禅/废","较明确"),
 (554,"梁元帝为西魏所杀","弑","明确"),
 (557,"梁禅陈/西魏禅周(两政权亡)","逼禅","明确"),
 (560,"北齐高演废高殷/北周宇文护废孝闵","废/弑","明确"),
 (568,"陈陈顼废临海王(废帝)","废","较明确"),
 (577,"北齐为北周所灭","武装终止","明确"),
 (581,"北周静帝禅杨坚,北周亡","逼禅","明确"),
]
ev_years=sorted({e[0] for e in EVENTS})
ALL=set(range(304,664))
def _C(n,k):
    if k<0 or k>n: return 0
    k=min(k,n-k); r=1
    for i in range(k): r=r*(n-i)//(i+1)
    return r
def stats(trigger_set, event_set, label):
    t=set(trigger_set)&ALL; e=set(event_set)&ALL
    hit=sorted(t&e); miss=sorted(e-t)      # 漏判: 事件年非触发
    tfp=sorted(t-e)                         # 触发年无事件
    n=len(ALL); expected=len(t)*len(e)/n
    N=n; K=len(e); draws=len(t); obs=len(hit)
    p=sum(_C(K,k)*_C(N-K,draws-k) for k in range(obs,min(K,draws)+1))/_C(N,draws)
    return {"label":label,"触发年":len(t),"事件年":len(e),"命中":hit,"命中数":obs,
            "漏判":miss,"触发年无事件数":len(tfp),
            "基线率_触发":round(len(t)/n,3),"基线率_事件":round(len(e)/n,3),
            "独立期望命中":round(expected,2),"超几何P(>=obs)":round(p,3)}
base=stats(trig,ev_years,"全样本(304–663)")
# 排除事后点名年 439,528,576,577
EXCL={439,528,576,577}
trig2=[y for y in trig if y not in EXCL]; ev2=[y for y in ev_years if y not in EXCL]
excl=stats(trig2,ev2,"排除439/528/576/577")
# 环形对照：完整六十年组同步圆周移位 k=1..59，再截 304–663
def shift_trig(k):
    s=set()
    for (nm,lo,up,start) in GROUPS:
        c0=IDX[gv(lo,up)]
        for off in range(60):
            if L[(c0+off+k)%60] in TRIG_VALUES: s.add(start+off)
    return s & ALL
def phase_shift(evset, obs):
    hs=[]
    ev=set(evset)&ALL
    for k in range(1,60):
        hs.append(len(shift_trig(k)&ev))
    ge=sum(1 for h in hs if h>=obs)
    return {"备择相位数":59,"命中分布min":min(hs),"max":max(hs),"mean":round(sum(hs)/len(hs),2),
            "达到或超过观测命中数的相位数":ge,"经验P(>=obs)":round((ge+1)/60,3)}
ps_full=phase_shift(ev_years, base["命中数"])
ps_excl=phase_shift(ev2, excl["命中数"])
OUT={"校验":"样例304/311/316/439/528/576/577全部吻合","触发年":trig,"事件":EVENTS,
     "全样本":base,"排除后点名年":excl,"相位平移零分布_全样本":ps_full,"相位平移零分布_排除":ps_excl}
json.dump(OUT,open(os.path.join(ROOT,"research","E-HJ02咸运实证.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("\n全样本:",base)
print("\n排除439/528/576/577:",excl)
print("\n相位平移_全样本:",ps_full)
print("相位平移_排除:",ps_excl)
