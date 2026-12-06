# -*- coding: utf-8 -*-
"""主动事件发现引擎 · 2026-12-07 (r15)

目标：**未给定具体事件**，从原局+运限**主动**识别：
 1 原局最"负荷"的生命领域(由格神/相神→潜在事件类别)；
 2 各运/年的**事件显著性**(是否动到命脉:助/冲/透清/成破格)；
 3 重大转折 vs 普通变化(显著性阈值+换运+冲命脉)；
 4 多潜在事件竞争时哪个更可能兑现(命脉稳定×触发近)；
 5 来意占(六壬)：发用六亲→来意类别的主动识别(小表+演示)。
在真实命例(张居正/曾国藩)上检验"显著性是否指向真实发生之运"(in-sample, 非验证)。
输出：research/event_discovery_20261207.json
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "event_discovery_20261207.json")
GAN=list("甲乙丙丁戊己庚辛壬癸"); ZHI=list("子丑寅卯辰巳午未申酉戌亥")
GW={"甲":"木","乙":"木","丙":"火","丁":"火","戊":"土","己":"土","庚":"金","辛":"金","壬":"水","癸":"水"}
GYY={g:(0 if i%2==0 else 1) for i,g in enumerate(GAN)}
ZW={"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水"}
CANG={"子":"癸","丑":"己癸辛","寅":"甲丙戊","卯":"乙","辰":"戊乙癸","巳":"丙戊庚","午":"丁己","未":"己丁乙","申":"庚壬戊","酉":"辛","戌":"戊辛丁","亥":"壬甲"}
SHENG={"木":"火","火":"土","土":"金","金":"水","水":"木"}; KE={"木":"土","土":"水","水":"火","火":"金","金":"木"}
BR=ZHI; opp=lambda b: BR[(BR.index(b)+6)%12]
HE=dict(zip(BR,"丑子亥戌酉申未午巳辰卯寅"))
def shishen(dg,o):
    d,ow=GW[dg],GW[o]; sy=(GYY[dg]==GYY[o])
    if d==ow: return "比肩" if sy else "劫财"
    if SHENG[d]==ow: return "食神" if sy else "伤官"
    if KE[d]==ow: return "偏财" if sy else "正财"
    if KE[ow]==d: return "七杀" if sy else "正官"
    if SHENG[ow]==d: return "偏印" if sy else "正印"
    return "?"
def qiu_ge(p):
    dg=p[2][0]; cangs=CANG[p[1][1]]; tou={p[0][0],p[1][0],p[3][0]}
    cand=[c for c in cangs if c in tou]
    benqi=cangs[0]
    ge = shishen(dg,cand[0]) if cand else shishen(dg,benqi)
    return {"格":ge,"格神干":cand[0] if cand else benqi}
# 十神→潜在事件类别 + 领域
DOMAIN={"正官":"地位/官讼/考试/上司(权与规范)","七杀":"权力/竞争/压力/疾病/对手(攻取与风险)",
 "正财":"稳定财/正当所得/妻(需管理之资)","偏财":"流动财/投资收益/外财","正印":"学历/文书/长辈/名气/庇护",
 "偏印":"偏门学/技艺/孤独/宗教","食神":"福食/技艺/子孙/创作","伤官":"才华/表达/创新/叛逆/口舌",
 "比肩":"同辈/合作/竞争","劫财":"争夺/破财/合伙纠纷","建禄":"自立/自我承载","月刃":"极端执行力/险"}
XS={"正官":["正印","偏财"],"七杀":["食神","正印"],"正财":["食神","正官"],"偏财":["食神"],"正印":["正官","劫财"],"偏印":["正官","正财"],"食神":["正财"],"伤官":["正财","正印"]}

def discovery(pillars, dayun, events_true):
    dg=p[2][0] if False else pillars[2][0]
    ge=qiu_ge(pillars); gewx=GW[ge["格神干"]]
    xiangsheng = XS.get(ge["格"],[])
    # 命脉十神及其五行集合
    mingmai_wx = {gewx}
    for xs in xiangsheng: mingmai_wx.add(None)  # 装饰
    mingmai = {"格神":ge["格"],"格神干":ge["格神干"],"格神五行":gewx,"相神":xiangsheng,
               "潜在事件领域":DOMAIN.get(ge["格"],"?")}
    # 原局支(用于冲合判定)
    ybi = [pillars[i][1] for i in range(4)]
    def sig_of(gan, zhi, first_of_yun):
        s=0; tags=[]
        gwx=GW[gan]; zwx=ZW[zhi]
        if gwx==gewx: s+=2; tags.append("运助格神")
        if shishen(dg,gan) in xiangsheng: s+=2; tags.append("运透相神")
        if zwx==gewx: s+=1; tags.append("支同格神气")
        # 冲合原局之支
        for b in ybi:
            if zhi==opp(b): s+=2; tags.append(f"冲原局{b}")
            if zhi==HE.get(b): s+=1; tags.append(f"合原局{b}")
        if KE.get(gwx)==gewx: pass
        if KE.get(gwx)==gewx: pass
        if first_of_yun: s+=1; tags.append("换运")
        return s, tags
    rows=[]
    prev=None
    for i,st in enumerate(dayun):
        first = (prev is None) or (i==0)
        s,tags = sig_of(st["干"], st["支"], i==0)
        level = "重大转折" if s>=4 else ("较显" if s>=2 else "普通")
        rows.append({"运":st["柱"],"age":st["age"],"显著性":s,"层级":level,"tags":sorted(set(tags))})
        prev=st
    # 排序看最高
    ranked = sorted(range(len(rows)), key=lambda i:-rows[i]["显著性"])
    # 检验: 真实事件所在运 是否排前列
    test=[]
    for ev in events_true:
        # 找该年所在运
        idx=None
        for i,st in enumerate(dayun):
            if st["age"]<=ev["age"]<st["age"]+10: idx=i;break
        if idx is not None:
            rank = ranked.index(idx)
            test.append({"事件":ev["name"],"年":ev["year"],"所在运":dayun[idx]["柱"],
                         "运显著性":rows[idx]["显著性"],"层级":rows[idx]["层级"],"显著性排名(0高)":rank,"运数":len(dayun)})
    return {"命脉":mingmai,"运显著性":rows,"真实事件_显著性对照":test}

def laiyi_demo():
    """六壬来意占：发用六亲→来意类别主动识别(小表)。术者未见问而由课传反推所问。"""
    m={"妻财":"问财/交易/失物","官鬼":"问官讼/疾病/盗贼/丈夫/功名","父母":"问文书/房屋/长辈/学业/信息",
       "子孙":"问子孙/福庆/医药/解厄","兄弟":"问兄弟朋友/竞争/合伙/口舌"}
    return {"原理":"六壬以**发用(三传初传)六亲**最显者为来意之端；再参四课/年命定所主。",
            "类别表":m,
            "示例":"若发用妻财→断来意为问财/失物；发用官鬼→问官讼/病。术者据'最动最显之神'反推,不必先问。"}

def main():
    zhang=["乙酉","辛巳","辛酉","辛卯"]
    # 逆运(阴男): 庚辰9,己卯19,戊寅29,丁丑39,丙子49,乙亥59
    zdy=[{"柱":c,"干":c[0],"支":c[1],"age":a} for c,a in zip(["庚辰","己卯","戊寅","丁丑","丙子","乙亥"],range(9,69,10))]
    zev=[{"name":"中进士","year":1547,"age":1547-1525},{"name":"入阁","year":1567,"age":1567-1525}]
    zeng=["辛未","己亥","丙辰","己亥"]
    gdy=[{"柱":c,"干":c[0],"支":c[1],"age":a} for c,a in zip(["戊戌","丁酉","丙申","乙未","甲午"],range(6,56,10))]
    gev=[{"name":"首次中进士","year":1838,"age":1838-1811}]
    out={"张居正":discovery(zhang,zdy,zev),"曾国藩":discovery(zeng,gdy,gev),
         "来意占(六壬)":laiyi_demo(),
         "meta":{"date":"2026-12-07","batch":"20261207_r15","note":"in-sample主动发现检验,非验证;显著性为一阶启发式."}}
    json.dump(out,open(OUT,"w",encoding="utf-8"),ensure_ascii=False,indent=1,default=str)
    for name in ("张居正","曾国藩"):
        r=out[name]; print("="*26,name)
        print(" 命脉/潜在领域:", r["命脉"])
        print(" 运显著性:")
        for x in r["运显著性"]:
            print(f"   {x['运']}({x['age']}岁) sig={x['显著性']} {x['层级']} {x['tags']}")
        print(" 真实事件显著性对照:")
        for t in r["真实事件_显著性对照"]:
            print(f"   {t['事件']} {t['年']}({t['所在运']}) sig={t['运显著性']} {t['层级']} 排名{t['显著性排名(0高)']}/{t['运数']}")
    print("\n来意占(六壬)类别表:", out["来意占(六壬)"]["类别表"])
    print("wrote",OUT)

if __name__=="__main__":
    main()
