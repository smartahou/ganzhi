# -*- coding: utf-8 -*-
"""子平命理结构引擎（给定四柱）· 2026-12-07 (r12)
研究 原局描述什么 / 格局·旺衰·调候·用神是否不同问题 / 大运改状态。
给定四柱运行（用合干支命型），不依赖有风险的公历→日柱换算；旺衰用序非连续。
输出：research/bazi_engine_20261207.json
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "bazi_engine_20261207.json")

GAN = list("甲乙丙丁戊己庚辛壬癸"); ZHI = list("子丑寅卯辰巳午未申酉戌亥")
GAN_WX = {"甲":"木","乙":"木","丙":"火","丁":"火","戊":"土","己":"土","庚":"金","辛":"金","壬":"水","癸":"水"}
GAN_YY = {g:(0 if i%2==0 else 1) for i,g in enumerate(GAN)}
ZHI_WX = {"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水"}
CANG = {"子":"癸","丑":"己癸辛","寅":"甲丙戊","卯":"乙","辰":"戊乙癸","巳":"丙戊庚","午":"丁己","未":"己丁乙","申":"庚壬戊","酉":"辛","戌":"戊辛丁","亥":"壬甲"}
SHENG = {"木":"火","火":"土","土":"金","金":"水","水":"木"}
KE = {"木":"土","土":"水","水":"火","火":"金","金":"木"}
TIAOHOU = {("甲","寅"):["丙","癸"],("甲","卯"):["庚","丙"],("甲","辰"):["庚","丁","壬"],("甲","巳"):["癸","丁","庚"],("甲","午"):["癸","丁","庚"],("甲","未"):["癸","丁","庚"],("甲","申"):["庚","丁","壬"],("甲","酉"):["庚","丁","丙"],("甲","戌"):["庚","甲","丁"],("甲","亥"):["庚","丁","丙"],("甲","子"):["丁","庚","丙"],("甲","丑"):["丁","庚","丙"],("丙","寅"):["壬","庚"],("丙","申"):["壬","戊"],("庚","寅"):["丙","甲","壬"],("庚","申"):["丁","甲"]}

def shishen(dg, o):
    d,ow = GAN_WX[dg], GAN_WX[o]; sy=(GAN_YY[dg]==GAN_YY[o])
    if d==ow: return "比肩" if sy else "劫财"
    if SHENG[d]==ow: return "食神" if sy else "伤官"
    if KE[d]==ow: return "偏财" if sy else "正财"
    if KE[ow]==d: return "七杀" if sy else "正官"
    if SHENG[ow]==d: return "偏印" if sy else "正印"
    return "?"

def wangshuai(dg, pillars):
    d=GAN_WX[dg]; m=ZHI_WX[pillars[1][1]]
    ling = "旺" if d==m else "相" if SHENG[m]==d else "休" if SHENG[d]==m else "囚" if KE[d]==m else "死"
    help_cnt=0
    for p in pillars:
        for c in CANG[p[1]]:
            if GAN_WX[c]==d or SHENG[GAN_WX[c]]==d: help_cnt+=1
    if ling in ("旺","相") and help_cnt>=2: s="身强"
    elif ling in ("休","囚","死") and help_cnt<=1: s="身弱"
    else: s="中和"
    return {"月令五行":m,"得令":ling,"通根助力计数":help_cnt,"强弱":s}

def geju(dg, pillars):
    bq=CANG[pillars[1][1]][0]; ss=shishen(dg,bq)
    GE={"正官":"正官格","七杀":"七杀格","正财":"正财格","偏财":"偏财格","食神":"食神格","伤官":"伤官格","正印":"正印格","偏印":"偏印格","比肩":"建禄格","劫财":"月刃格"}
    return {"月令":pillars[1][1],"本气":bq,"本气十神":ss,"格局":GE.get(ss,"?")}

def yong_fuyi(dg, ws):
    d=GAN_WX[dg]; yin=[k for k,v in SHENG.items() if v==d][0]; guan=[k for k,v in KE.items() if v==d][0]
    if ws["强弱"]=="身弱": return {"准则":"扶抑","方向":"扶(印比)","用神五行":[yin,d]}
    if ws["强弱"]=="身强": return {"准则":"扶抑","方向":"抑(财官食伤)","用神五行":[KE[d],guan,SHENG[d]]}
    return {"准则":"扶抑","方向":"中和(随格)","用神五行":[]}

def yong_geju(gj):
    mp={"正官格":["正官(官星)","印"],"七杀格":["食神制杀","印化杀"],"正财格":["食伤生财","官护财"],"偏财格":["食伤生财"],"食神格":["财"],"伤官格":["财","印制伤"],"正印格":["官","比"],"偏印格":["官","财制枭"],"建禄格":["财官"],"月刃格":["七杀制刃"]}
    return {"准则":"格局","格局":gj["格局"],"用神(法)":mp.get(gj["格局"],["?"])}

def dayun(yue, yn, gender, qiyun, n=10):
    yang=GAN_YY[yn]==0; fwd=(yang and gender=="男") or ((not yang) and gender=="女")
    gi=GAN.index(yue[0]); zi=ZHI.index(yue[1]); steps=[]
    for k in range(1,n+1):
        d=1 if fwd else -1
        steps.append({"age":qiyun+10*(k-1),"柱":GAN[(gi+d*k)%10]+ZHI[(zi+d*k)%12]})
    return {"顺逆":"顺" if fwd else "逆","起运岁":qiyun,"大运":steps}

def analyze(name, pillars, gender, qiyun):
    dg=pillars[2][0]; ws=wangshuai(dg,pillars); gj=geju(dg,pillars)
    fy=yong_fuyi(dg,ws); gy=yong_geju(gj); th=TIAOHOU.get((dg,pillars[1][1]))
    th_res={"准则":"调候","用神(干)":th} if th else {"准则":"调候","用神(干)":"表外(未收录)"}
    dy=dayun(pillars[1], pillars[0][0], gender, qiyun)
    tg={p:shishen(dg,p[0]) for p in pillars}
    return {"命例":name,"四柱":pillars,"日主":dg,"十神(年月日时干)":tg,"旺衰":ws,"格局":gj,
            "用神_扶抑":fy,"用神_格局":gy,"用神_调候":th_res,"大运":dy,
            "三准则集合示例":[fy.get("方向"),gy.get("用神(法)"),th_res.get("用神(干)")]}

def main():
    cases=[("例A 甲日主生申月(秋金旺)",["壬申","戊申","甲申","庚午"],"男",7),
           ("例B 丙日主生寅月(春木旺)",["甲寅","丙寅","丙午","戊子"],"男",3)]
    out=[analyze(n,p,g,q) for n,p,g,q in cases]
    json.dump({"meta":{"date":"2026-12-07","batch":"20261207_r12",
               "scope":"子平结构引擎(给定四柱);旺衰序非连续;三准则用神分歧机制演示;非命运验证。"},
               "cases":out}, open(OUT,"w",encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    for r in out:
        print("="*26, r["命例"])
        print(" 四柱:", r["四柱"], "日主:", r["日主"], "十神:", r["十神(年月日时干)"])
        print(" 旺衰:", r["旺衰"])
        print(" 格局:", r["格局"])
        print(" 用神·扶抑:", r["用神_扶抑"])
        print(" 用神·格局:", r["用神_格局"])
        print(" 用神·调候:", r["用神_调候"])
        print(" 大运:", r["大运"]["顺逆"], "起", r["大运"]["起运岁"], "岁 |", [s["柱"] for s in r["大运"]["大运"][:4]])
        print(" 三准则输出:", r["三准则集合示例"])
    print("wrote", OUT)

if __name__ == "__main__":
    main()
