# -*- coding: utf-8 -*-
"""R15a: run the pre-registered 弃印就财 skeleton on the frozen 119-chart base.
Existing purpose/strength/capacity models are not modified. Nomination only."""
import json
from collections import Counter
from yuanhai.engine import experimental_r14 as r14, experimental_r13 as r13, experimental_r15 as r15
from yuanhai.tools import r13b_audit as base, r13ab_audit as ab, r13ag_audit as ag, r13f_audit as f
from yuanhai.tools.r9_external_strength import calendar_consistent

WORLDS=("H11","H13")

def predict(p,dy=None,yr=None):
    c,g,pr,w=f.predict(p,dy,yr)
    out={}
    for m in WORLDS:
        match=r14.strength(c,g,w[m])
        x=r14.independent_reserve(c,g,w[m],match)
        gr=r14.grounded_strength(c,g,w[m],match)
        purpose=r13.purpose_experiment(c,g,pr,w[m])
        cap4=r13.capacity_uncertainty(c,g,w[m],purpose["承受"])
        cg=r13.capacity_grounding(c,g,w[m],cap4)
        sw=r15.use_switch(c,g,w[m],purpose,gr)
        out[m]={"P3":purpose["目标"]["P3"],"G4":x["模型"]["G4"],"G8":gr["模型"]["G8"],
                "C4":cap4["结果"],"C5a":cg["C5a"],"C6":cg["C6"],"S1":sw}
    return out

def run():
    known=ab.known()
    for path in (ab.PATH,ag.PATH):
        known|={tuple(x["pillars"]) for x in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"] if calendar_consistent(x["pillars"])}
    stats={m:Counter() for m in WORLDS};rows=[]
    for p in sorted(known):
        x=predict(p)
        for m,v in x.items():
            stats[m][v["S1"]["S1"]]+=1
            if v["S1"]["S1"]!="不适用":
                stats[m][v["S1"]["S1"]+":"+("财已在P3" if "财" in v["P3"] else "P3无财")]+=1
        rows.append({"四柱":list(p),"模型":x})
    nominate={m:[r for r in rows if r["模型"][m]["S1"]["S1"]=="实验提名财竞争"] for m in WORLDS}
    dead={m:[r for r in rows if r["模型"][m]["S1"]["S1"].startswith("欠定")] for m in WORLDS}
    endpoints=[]
    for ident,p,scope in [
        ("R14D-02","丁亥 戊申 壬申 丙午","评注弃印就财"),
        ("R14D-01","己未 己巳 丁未 辛丑","有官有寿非弱"),
        ("A663","癸亥 癸亥 甲寅 甲子","印旺无财发福不厚（对照）"),
        ("A661","戊戌 庚申 癸酉 庚申","官印两全（月印但财无锚）"),
        ("A665","甲寅 庚午 戊戌 壬子","财能冲印（明确受损）"),
        ("A452","辛丑 丁酉 丁巳 丁未","身旺能任财（月财非印）"),
        ("A456","庚申 乙酉 丙申 丙申","不能胜财（无印）"),
        ("X-YH-002","乙酉 壬午 壬午 癸卯","身弱不能任财")]:
        endpoints.append({"id":ident,"四柱":p.split(),"口径":scope,"模型":predict(p.split())})
    return {"去重":len(known),"统计":stats,"提名":nominate,"死绝否决":dead,"端点":endpoints,
            "限制":"S1为按L2845/2585/346/4429预登记的触发骨架，偏正未分；单正端点R14D-02来自评注，未见独立负例；不得按覆盖选优，不删印功能，不判唯一用神/成格。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R15A_AUDIT_SAVED "+str(out))
