# -*- coding: utf-8 -*-
# E-TF02 provisional: Taiyi YIN-DUN 19-36 holdout, 主大将/客大将 亲任. Single-party transcription.
# A=旺相; B(居囚/受掩->无; 旺相&发&无冲突->有; 非旺相未发无冲突->无; else None); C=B else A.
import json
WANG={"王","旺","相"}; FEI={"休","囚","死"}; CONF=("关","迫","挟","格")
R=[
(19,"主大","王",1,"","大","发而乘王气可以大举兵卒"),(19,"客大","死",1,"","未定","发乘死气"),
(20,"主大","相",0,"关","无","值关客参不利有为乘相气不宜出兵"),(20,"客大","休",1,"","限","发乘休气宜出兵近邀不宜深入"),
(21,"主大","休",0,"关","无","关客大不利有为乘休气"),(21,"客大","休",0,"关","无","关主大不利有为乘休气"),
(22,"主大","王",0,"关","无","关客大不利有为乘王气不为妄动"),(22,"客大","王",0,"关","无","关主大乘王气不利有为"),
(23,"主大","王",1,"","限","发乘王气可以出兵微得利即回兵"),(23,"客大","囚",1,"","无","发乘囚气不利大将惟宜运谋不宜攻战"),
(24,"主大","死",0,"迫","无","内值迫不利有为乘死气扬兵拒敌不宜交战"),(24,"客大","休",0,"囚迫","无","值囚迫不利有为乘休气陈兵待敌不宜交战"),
(25,"主大","休",0,"格挟","无","值格又受挟乘休气宜陈兵待敌不宜出兵"),(25,"客大","死",1,"","无","发而乘死气不宜出兵攻战"),
(26,"主大","相",0,"掩","无","受掩始击乘相气宜运筹帷幄不可出战"),(26,"客大","囚",1,"","无","发乘囚气算中无大将惟可运谋遣将不宜攻战"),
(27,"主大","休",0,"囚","无","为太乙所囚乘休气不宜深入远举宜据险"),(27,"客大","王",0,"迫","无","值迫而受制于始击乘王气不利有为宜坚壁固守"),
(28,"主大","相",0,"囚","无","值囚乘相气算中无将宜运筹遣将"),(28,"客大","未定",0,"杜塞","无","客算杜塞无门二将不出宜坚壁固守"),
(29,"主大","囚",1,"","无","发乘囚气算无将宜设策遣将不宜出兵"),(29,"客大","未定",0,"杜塞","无","客算杜塞无门客二将不出"),
(30,"主大","囚",0,"格","无","值格上下失和乘囚气惟宜运谋设策不宜出兵"),(30,"客大","相",0,"囚","无","值囚乘相气不宜出兵宜发兵按伏邀击"),
(31,"主大","囚",0,"囚","无","值囚乘囚气宜守城运策遣兵追击可获胜"),(31,"客大","相",1,"","大","发乘相气可以兴师大举深入贼境取胜"),
(32,"主大","囚",0,"囚","无","值囚乘囚气宜设策遣伏待敌不宜出兵"),(32,"客大","死",1,"迫","无","发值迫乘死气不宜出兵宜固守"),
(33,"主大","死",0,"迫","无","值迫乘死气不宜出兵攻战"),(33,"客大","相",0,"关","大","值关主参乘相气可以出兵指挥攻击取胜"),
(34,"主大","死",0,"囚关","无","值囚关乘死气不宜展阵交锋宜固守"),(34,"客大","囚",1,"","无","发乘囚气宜用策遣兵邀击可小胜不宜交战"),
(35,"主大","未定",0,"杜塞","无","主算杜塞无门二将不出"),(35,"客大","休",0,"迫","无","外值迫乘休气整兵固守不宜出兵"),
(36,"主大","未定",0,"杜塞","无","主算杜塞无门主二将不出坚壁固守"),(36,"客大","休",1,"","无","发乘休气算中无将不宜出兵惟运伏兵有小胜"),
]
def juqiu(r): return "囚" in r[4]
def shouyan(r): return ("掩" in r[4]) and ("掩主" not in r[4]) and ("掩客" not in r[4])
def conflict(r): return any(k in r[4] for k in CONF)
def wei(r): return any(k in r[6] for k in ["遣","运谋","运筹","设策","按伏"])
def pA(r): return True if r[2] in WANG else (False if r[2] in FEI else None)
def pB(r):
    if juqiu(r) or shouyan(r): return False
    if r[2] in WANG and r[3]==1 and not conflict(r): return True
    if r[2] in FEI and r[3]==0 and not conflict(r): return False
    return None
def pC(r):
    b=pB(r); return b if b is not None else pA(r)
def out(r,mode):
    p=r[5]
    if p=="未定": return None
    if mode=="any": return p in ("大","限")
    if p=="大": return True
    if p=="限": return not wei(r)
    return False
N=len(R); res={"N":N,"rows":[{"局":r[0],"将":r[1],"气":r[2],"发":r[3],"关系":r[4],"许可":r[5],"断":r[6]} for r in R],"score":{},"split":{}}
for mode in ["any","self"]:
    sc={}
    for nm,pf in [("A",pA),("B",pB),("C",pC)]:
        cov=corr=fp=fn=ab=0
        for r in R:
            y=out(r,mode); q=pf(r)
            if y is None: continue
            if q is None: ab+=1; continue
            cov+=1
            if q==y: corr+=1
            elif q and not y: fp+=1
            else: fn+=1
        sc[nm]={"cover":cov,"correct":corr,"overall":round(corr/N,3),"fp":fp,"fn":fn,"abstain":ab}
    both=ca=cb=cc=0
    for r in R:
        y=out(r,mode)
        if y is None: continue
        a,b,c=pA(r),pB(r),pC(r)
        if None in (a,b,c): continue
        both+=1; ca+=(a==y); cb+=(b==y); cc+=(c==y)
    sc["common"]={"n":both,"A":ca,"B":cb,"C":cc}
    res["score"][mode]=sc
    errs=[{"局":r[0],"将":r[1],"气":r[2],"发":r[3],"关系":r[4],"许":r[5],"C":pC(r),"实":out(r,mode)} for r in R if out(r,mode) is not None and pC(r) is not None and pC(r)!=out(r,mode)]
    res["split"][mode]=errs
json.dump(res,open("research/E-TF02_result_20260616.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("best-effort dump; N=",N)
print(json.dumps(res["score"],ensure_ascii=False,indent=1))
