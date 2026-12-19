# -*- coding: utf-8 -*-
"""R15b: print-vs-wealth competition corpus, S1 tightening (S1b) and the
杀重身轻 principal-carrier skeleton K6. No frozen model is modified.
Textual contrasts are recorded without converting them into edge facts."""
import json
from collections import Counter
from yuanhai.engine import experimental_r14 as r14, experimental_r13 as r13, experimental_r15 as r15
from yuanhai.tools import r13b_audit as base, r13ab_audit as ab, r13ag_audit as ag
from yuanhai.tools import r13f_audit as f, r12e_strength_audit as labels
from yuanhai.tools.r9_external_strength import calendar_consistent

WORLDS=("H11","H13")

def predict(p):
    c,g,pr,w=f.predict(p)
    out={}
    for m in WORLDS:
        match=r14.strength(c,g,w[m])
        gr=r14.grounded_strength(c,g,w[m],match)
        purpose=r13.purpose_experiment(c,g,pr,w[m])
        out[m]={"G8":gr["模型"]["G8"],"P3":purpose["目标"]["P3"],
                "S1":r15.use_switch(c,g,w[m],purpose,gr)}
    out["K6"]=r15.killer_over_print(c,g)
    return out

def run():
    known=ab.known()
    for path in (ab.PATH,ag.PATH):
        known|={tuple(x["pillars"]) for x in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"] if calendar_consistent(x["pillars"])}
    stats={m:Counter() for m in WORLDS};k6=Counter();rows=[]
    for p in sorted(known):
        x=predict(p)
        for m in WORLDS:
            stats[m]["S1:"+x[m]["S1"]["S1"]]+=1
            stats[m]["S1b:"+x[m]["S1"]["S1b"]]+=1
            sw=x[m]["S1"]
            if sw["月令本气十神"] in r15.PRINT and sw["财锚载体"] and x[m]["G8"]!="旺":
                stats[m]["近域身弱月印有财"]+=1
            if sw["月令本气十神"] in r15.PRINT and x[m]["G8"]=="旺" and not sw["财锚载体"]:
                stats[m]["近域身旺月印无财"]+=1
        k6[x["K6"]["K6"]]+=1
        rows.append({"四柱":list(p),"模型":x})
    weak_k6=[r["四柱"] for r in rows if r["模型"]["K6"]["K6"]=="弱候选"]
    score={m:Counter() for m in WORLDS};k6score=Counter()
    lrows=[]
    labels_=[r for r in labels.run()["逐例"] if r["分组"] in ("A明确全局","A明确全局（旧R5补标签）","异本明确（暂校读）","新增明确（评注）")]
    for r in labels_:
        x=predict(r["四柱"])
        z=x["K6"]["K6"]
        k6score["吻合" if z=="弱候选" and r["标签"]=="弱" else "冲突" if z=="弱候选" and r["标签"]=="旺" else "弃权"]+=1
        for m in WORLDS:
            score[m]["S1:"+("提名" if x[m]["S1"]["S1"]=="实验提名财竞争" else "不提名")+":"+r["标签"]]+=1
        lrows.append({**r,"模型":x})
    endpoints=[]
    for ident,p,scope in [
        ("R12E-02","甲寅 癸酉 乙酉 乙酉","评注身弱；年支帝旺非自根"),
        ("R12E-03","戊寅 壬戌 壬戌 己酉","杀重身轻相对语境；G11欠定缺口"),
        ("C-YH-010","甲午 丙寅 庚子 丙子","明确弱；旧标签"),
        ("C-YH-021","丙子 辛卯 丙子 辛卯","兼身又弱；官本气2=印本气2"),
        ("A1022","庚子 戊寅 戊子 丁巳","身弱难敌；杀1=印1"),
        ("X-YH-005","辛亥 庚子 甲申 乙丑","无本气根得长生"),
        ("R11G-01","甲午 丁卯 戊子 戊午","中气根不计储备"),
        ("H5-01","乙卯 癸未 辛酉 戊子","得地耐冲旺"),
        ("X-YH-001","己未 戊辰 甲寅 癸酉","日支自根挡K6"),
        ("R14D-02","丁亥 戊申 壬申 丙午","弃印就财端点"),
        ("A663","癸亥 癸亥 甲寅 甲子","印旺无财对照"),
        ("A661","戊戌 庚申 癸酉 庚申","官印两全"),
        ("A667","己卯 丁卯 丙辰 壬辰","官印两全；财无锚")]:
        assert len(p.split())==4
        endpoints.append({"id":ident,"四柱":p.split(),"口径":scope,"模型":predict(p.split())})
    text=[
        ("L450","大抵财不论偏正，皆喜印綬，必能发福","财喜印，反‘弃印’的单向读法"),
        ("L639","最怕行印綬死绝之运","印绶行运反条件"),
        ("L643","忌土破印，要行生旺之乡，怕行死绝之地","印绶忌财伤"),
        ("L669","月逢印綬喜官星…死绝运临身不利，后行财运百无成","印格行财运百无成"),
        ("L671","印綬官星运气纯…如行死绝并财地，无救番为泉下人","印绶官星见死绝并财地"),
        ("L697","印綬如经死绝乡，怕财仍旧怕空亡","印绶死绝怕财"),
        ("L2845","弃印就财明偏正","方向语，要求辨偏正"),
        ("L2847","弃财就杀论刚柔","对偶方向语"),
        ("L4429","印綬見財，運又重見，坐下死絕，必歸黃泉","弃印就财的坐下死绝反条件"),
        ("L2585","伤官财印俱彰…身旺者用财，身弱者用印；用财去印，用印去财","财印相代"),
        ("L663","此日用癸为印，印却旺；缘无财星相助，发福不厚","印旺无财对照"),
        ("L4176","有弃命就财、就杀、就官者","从格语域分列"),
        ("L4533","阴火酉月，弃命就财；北方入格，南则为灾","从财格语域分列")]
    return {"去重":len(known),"统计":stats,"K6统计":k6,"K6弱候选":weak_k6,"K6评分14":k6score,
            "S1标签交叉":{m:score[m] for m in WORLDS},"逐例":lrows,"端点":endpoints,"竞争文本":text,
            "限制":"S1/S1b/K6为预登记骨架；S1b只加印本气根收紧；K6只比较本气载体数且无自根，不并G。竞争文本是方向语，不逐边转化，偏正/刚柔未实现。全部同源开发检验，非独立盲测。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R15B_AUDIT_SAVED "+str(out))
