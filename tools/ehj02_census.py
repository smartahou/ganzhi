# -*- coding: utf-8 -*-
"""E-HJ02 完整普查：304–663 各政权君主更替（明确强制）→ 按政权-年 / 日历年 双口径重算。
一次性研究，不改主库。年卦沿用 compute_ehj02 的圆图算法。
保留效应量(RR)、置信区间与不确定性；不显著≠证伪。
"""
import json, os, math
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)

# ---- 年卦/触发（同 compute_ehj02）----
TRI={"乾":7,"坤":0,"震":4,"巽":3,"坎":2,"离":5,"艮":1,"兑":6}
def gv(lo,up): return (TRI[lo]<<3)|TRI[up]
full=list(range(32,64))+list(range(31,-1,-1))
L=[v for v in full if v not in {63,0,18,45}]
IDX={v:i for i,v in enumerate(L)}
TRIG_VALS={gv("乾","坤"),gv("坤","乾"),gv("坎","离"),gv("离","坎"),gv("震","震"),
           gv("艮","艮"),gv("兑","兑"),gv("巽","巽"),gv("震","艮"),gv("兑","巽"),gv("巽","兑"),gv("艮","震")}
GROUPS=[("革","离","兑",304),("大过","巽","兑",364),("萃","坤","兑",424),
        ("蹇","艮","坎",484),("小过","艮","震",544),("遁","艮","乾",604)]
def is_trigger(y):
    for (nm,lo,up,start) in GROUPS:
        if start<=y<start+60:
            return L[(IDX[gv(lo,up)]+(y-start))%60] in TRIG_VALS
    return False
TRIG={y for y in range(304,664) if is_trigger(y)}

# ---- 政权（name,start,end,region）clipped 304–663 ----
REG=[
 ("西晋",265,316,"中原"),("东晋",317,420,"南"),
 ("成汉",304,347,"十六国"),("前赵(汉赵)",304,329,"十六国"),("后赵",319,351,"十六国"),
 ("冉魏",350,352,"十六国"),("前凉",301,376,"十六国"),("前燕",337,370,"十六国"),
 ("前秦",351,394,"十六国"),("后秦",384,417,"十六国"),("后燕",384,407,"十六国"),
 ("南燕",398,410,"十六国"),("北燕",407,436,"十六国"),("西秦",385,431,"十六国"),
 ("夏",407,431,"十六国"),("后凉",386,403,"十六国"),("南凉",397,414,"十六国"),
 ("北凉",397,439,"十六国"),("西凉",400,421,"十六国"),
 ("宋",420,479,"南"),("齐",479,502,"南"),("梁",502,557,"南"),("陈",557,589,"南"),
 ("北魏",386,534,"北"),("东魏",534,550,"北"),("西魏",535,557,"北"),("北齐",550,577,"北"),("北周",557,581,"北"),
 ("隋",581,618,"中原"),("唐",618,663,"中原"),
]
def clip_regimes():
    out=[]
    for (n,s,e,r) in REG:
        s2=max(s,304); e2=min(e,663)
        if s2<=e2: out.append((n,s2,e2,r))
    return out
REGC=clip_regimes()

# ---- 明确强制更替事件（政权,年,类型,置信）----
EV=[
 # 西晋
 ("西晋",311,"怀帝被俘","高"),("西晋",313,"怀帝被杀","高"),("西晋",316,"愍帝出降·西晋亡","高"),
 # 东晋
 ("东晋",322,"王敦兵临受制(未废)","中"),("东晋",371,"桓温废海西公","高"),
 ("东晋",396,"孝武帝被弑","高"),("东晋",403,"桓玄篡(废安帝)","高"),("东晋",418,"安帝被弑","高"),
 ("东晋",420,"恭帝禅刘裕·东晋亡","高"),
 # 成汉
 ("成汉",334,"李越弑李班(李期立)","中"),("成汉",338,"李寿废李期自立","中"),("成汉",347,"李势降晋·成汉亡","高"),
 # 前赵
 ("前赵(汉赵)",310,"刘聪弑刘和","高"),("前赵(汉赵)",318,"靳准弑刘粲","高"),("前赵(汉赵)",329,"刘曜被擒·前赵亡","高"),
 # 后赵
 ("后赵",334,"石虎废石弘自立","高"),("后赵",349,"石虎崩·诸子相残","中"),("后赵",350,"冉闵灭后赵(杀石鉴)","高"),
 ("冉魏",352,"冉闵被擒杀·冉魏亡","高"),
 # 前凉
 ("前凉",320,"张寔被弑","高"),("前凉",353,"张祚废张曜灵","中"),("前凉",355,"张祚被弑","中"),
 ("前凉",363,"张天锡弑张玄靓","中"),("前凉",376,"前凉降前秦","高"),
 # 前燕
 ("前燕",370,"前燕亡于前秦","高"),
 # 前秦
 ("前秦",357,"苻生被弑(苻坚)","高"),("前秦",385,"苻坚被姚苌杀","高"),("前秦",394,"苻登被杀·前秦亡","高"),
 # 后秦
 ("后秦",417,"姚泓降刘裕·后秦亡","高"),
 # 后燕
 ("后燕",398,"慕容宝被弑","高"),("后燕",401,"慕容盛被弑","中"),("后燕",407,"慕容熙被弑","高"),
 # 南燕
 ("南燕",410,"慕容超被刘裕灭·南燕亡","高"),
 # 北燕
 ("北燕",409,"高云被弑(冯跋)","中"),("北燕",436,"冯弘奔高丽·北燕亡","高"),
 # 西秦
 ("西秦",400,"西秦亡于后秦","高"),("西秦",412,"乞伏乾归被弑","中"),("西秦",431,"西秦亡于夏","高"),
 # 夏
 ("夏",428,"赫连昌被北魏擒","高"),("夏",431,"赫连定被擒·夏亡","高"),
 # 后凉
 ("后凉",400,"吕绍被吕纂弑","中"),("后凉",401,"吕纂被吕隆弑","中"),("后凉",403,"后凉降后秦","高"),
 # 南凉
 ("南凉",414,"南凉亡于西秦","高"),
 # 北凉
 ("北凉",439,"沮渠牧犍降北魏·北凉亡","高"),
 # 西凉
 ("西凉",420,"李歆被北凉杀","中"),("西凉",421,"西凉亡","高"),
 # 宋
 ("宋",424,"少帝被废杀","高"),("宋",453,"刘劭弑文帝","高"),("宋",465,"前废帝被弑","高"),
 ("宋",477,"后废帝被弑","高"),("宋",479,"顺帝禅齐·宋亡","高"),
 # 齐
 ("齐",494,"郁林王被废杀","高"),("齐",494,"海陵王被废(萧鸾立)","高"),("齐",501,"东昏侯被弑","高"),("齐",502,"和帝禅梁·齐亡","高"),
 # 梁
 ("梁",549,"梁武帝困死(侯景)","高"),("梁",551,"侯景废简文帝","高"),("梁",554,"元帝被西魏杀","高"),("梁",557,"敬帝禅陈·梁亡","高"),
 # 陈
 ("陈",568,"陈顼废临海王","中"),("陈",589,"陈亡于隋","高"),
 # 北魏
 ("北魏",409,"道武帝被弑","高"),("北魏",452,"太武帝被宗爱弑","高"),("北魏",471,"献文帝内禅(冯太后)","中"),
 ("北魏",476,"献文帝被冯太后毒杀","中"),("北魏",528,"河阴之变(沉太后幼主)","高"),
 ("北魏",531,"尔朱氏立节闵(前废帝)","中"),("北魏",532,"高欢废节闵立孝武","中"),("北魏",534,"孝武西奔·东西分裂","高"),
 # 东魏/西魏
 ("东魏",550,"孝静帝禅北齐","高"),("西魏",557,"恭帝禅北周","高"),
 # 北齐
 ("北齐",560,"高演废高殷","高"),("北齐",577,"后主幼主被俘·北齐亡","高"),
 # 北周（核实：孝闵帝557被宇文护废，明帝560被宇文护毒弑，宣帝579内禅，静帝581禅隋）
 ("北周",557,"宇文护废孝闵帝","高"),("北周",560,"宇文护弑明帝","高"),("北周",579,"宣帝内禅静帝","中"),("北周",581,"静帝禅隋·北周亡","高"),
 # 隋
 ("隋",604,"文帝崩(疑弑,杨广)","中"),
 # 唐(618–663窗内)
 ("唐",626,"玄武门之变(高祖内禅,太宗立)","高"),
]
EV=[e for e in EV if 304<=e[1]<=663]

# ---- 口径计算 ----
def CH(n,k):
    if k<0 or k>n: return 0
    k=min(k,n-k); r=1
    for i in range(k): r=r*(n-i)//(i+1)
    return r
def hyper_p(N,K,draws,obs):
    return sum(CH(K,k)*CH(N-K,draws-k) for k in range(obs,min(K,draws)+1))/CH(N,draws)
def rr_ci(a,nt,b,nb):
    # a=事件&触发, nt=触发总数; b=事件&非触发, nb=非触发总数
    p1=a/nt if nt else 0; p0=b/nb if nb else 0
    rr=(p1/p0) if p0>0 else float('inf')
    # Katz CI on log RR (a,b>0)
    se=math.sqrt(1/a-1/nt+1/b-1/nb) if (a>0 and b>0 and nt>0 and nb>0 and a<nt and b<nb) else None
    if se and rr not in (0,float('inf')):
        lo=rr*math.exp(-1.96*se); hi=rr*math.exp(1.96*se)
    else: lo=hi=None
    return p1,p0,rr,lo,hi

def cal_year(event_years, label, exclude=set()):
    E=set(event_years)-exclude; T=set(TRIG)-exclude
    N=len([y for y in range(304,664) if y not in exclude])
    a=len(E&T); nt=len(T); b=len(E-T); nb=N-nt
    p1,p0,rr,lo,hi=rr_ci(a,nt,b,nb)
    return {"口径":"日历年","label":label,"N":N,"触发年":nt,"事件年":len(E),
            "命中":a,"漏判":len(E-T),"期望":round(nt*len(E)/N,2),
            "P_超几何":round(hyper_p(N,len(E),nt,a),3),
            "率_触发":round(p1,3),"率_非触发":round(p0,3),"RR":round(rr,2) if rr!=float('inf') else 'inf',
            "RR95CI":[round(lo,2) if lo else lo,round(hi,2) if hi else hi]}
def regime_year(events, label, exclude=set()):
    evset={(r,y) for (r,y,t,c) in events}
    ry_all=[]; ry_trig=[]; ry_ev=[]; ry_ev_trig=[]
    for (n,s,e,reg) in REGC:
        for y in range(s,e+1):
            if y in exclude: continue
            k=(n,y); ry_all.append(k)
            if y in TRIG: ry_trig.append(k)
            if k in evset:
                ry_ev.append(k)
                if y in TRIG: ry_ev_trig.append(k)
    N=len(ry_all); E=len(ry_ev); nt=len(ry_trig); a=len(ry_ev_trig); b=E-a; nb=N-nt
    p1,p0,rr,lo,hi=rr_ci(a,nt,b,nb)
    return {"口径":"政权-年","label":label,"N":N,"触发政权年":nt,"事件政权年":E,
            "命中":a,"期望":round(nt*E/N,2),"P_超几何":round(hyper_p(N,E,nt,a),3),
            "率_触发":round(p1,3),"率_非触发":round(p0,3),
            "RR":round(rr,2) if rr!=float('inf') else 'inf',"RR95CI":[round(lo,2) if lo else lo,round(hi,2) if hi else hi]}

ev_years=sorted({e[1] for e in EV})
hi_events=[e for e in EV if e[3]=="高"]
hi_years=sorted({e[1] for e in hi_events})
EXCL={439,528,576,577}   # E-HJ02 事后点名年（439/576非触发；528/577触发+事件）
RES={}
RES["日历年_全普查"]=cal_year(ev_years,"全普查")
RES["日历年_仅高置信"]=cal_year(hi_years,"仅高置信")
RES["日历年_排除点名年"]=cal_year(ev_years,"排除439/528/576/577",EXCL)
RES["政权年_全普查"]=regime_year(EV,"全普查")
RES["政权年_仅高置信"]=regime_year(hi_events,"仅高置信")
RES["政权年_排除点名年"]=regime_year(EV,"排除439/528/576/577",EXCL)
# 完整周期相位平移（六十年组同步圆周移位，再截 304–663）
def shift_trig(k):
    s=set()
    for (nm,lo,up,start) in GROUPS:
        c0=IDX[gv(lo,up)]
        for off in range(60):
            if L[(c0+off+k)%60] in TRIG_VALS: s.add(start+off)
    return {y for y in s if 304<=y<=663}
def phase_cal(evset,obs):
    ev=set(evset); hs=[len(shift_trig(k)&ev) for k in range(1,60)]
    ge=sum(1 for h in hs if h>=obs)
    return {"备择相位":59,"命中min":min(hs),"max":max(hs),"mean":round(sum(hs)/len(hs),2),
            "达到或超过观测的相位":ge,"经验P(>=obs)":round((ge+1)/60,3)}
PH_FULL=phase_cal(ev_years,RES["日历年_全普查"]["命中"])
PH_HI=phase_cal(hi_years,RES["日历年_仅高置信"]["命中"])
# 同年政权间相关性
from collections import Counter as _C
yc=_C(e[1] for e in EV)
multi=sorted([y for y,c in yc.items() if c>=2])
CLUSTER={"事件年数":len(yc),"含≥2政权更替的事件年数":len(multi),"多重年示例":multi[:12],
         "说明":"同年多政权更替高度相关。政权-年口径会重复计权(反保守);故以日历年(每年1次判定)为主口径,政权-年二级参考。"}

OUT={"说明":"304–663 君主更替完整普查(明确废/弑/逼禅/武装终止),正史人工整理,含置信分级;北周年代已核实(孝闵557废/明帝560弑),并补唐618-663。",
     "政权数":len(REGC),"政权-年_总":RES["政权年_全普查"]["N"],
     "触发年数":len(TRIG),"事件年_全":len(ev_years),"事件年_高置信":len(hi_years),
     "事件条数":len(EV),"北周事件":[e for e in EV if e[0]=="北周"],
     "事件年列表":ev_years,"排除后点名年":sorted(EXCL),
     "相位平移_日历年_全":PH_FULL,"相位平移_日历年_高置信":PH_HI,
     "同年相关性":CLUSTER,"结果":RES}
json.dump(OUT,open(os.path.join(ROOT,"research","E-HJ02咸运普查.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("政权数",len(REGC),"政权-年",OUT["政权-年_总"],"触发年",len(TRIG))
print("事件年(全)",len(ev_years),"事件年(高置信)",len(hi_years),"事件条",len(EV))
print("北周事件:",OUT["北周事件"])
print("相位平移_全:",PH_FULL)
print("相位平移_高置信:",PH_HI)
print("同年相关性:",CLUSTER["含≥2政权更替的事件年数"],"/",CLUSTER["事件年数"],CLUSTER["多重年示例"])
for k,v in RES.items(): print("\n",k,":",v)
