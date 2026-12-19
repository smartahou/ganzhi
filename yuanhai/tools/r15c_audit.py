# -*- coding: utf-8 -*-
"""R15c: scoped 印/财 readings (S2, S2负, S3) against the 印绶格 corpus.
S1/K6 remain unchanged; nothing here edits frozen models."""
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
        s1=r15.use_switch(c,g,w[m],purpose,gr)
        s2=r15.switch_refined(c,g,w[m],purpose,gr)
        out[m]={"G8":gr["模型"]["G8"],"P3":purpose["目标"]["P3"],"S1":s1,"RS":s2}
    out["K6"]=r15.killer_over_print(c,g)
    return out

def run():
    known=ab.known()
    for path in (ab.PATH,ag.PATH):
        known|={tuple(x["pillars"]) for x in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"] if calendar_consistent(x["pillars"])}
    stats={m:Counter() for m in WORLDS};rows=[]
    for p in sorted(known):
        x=predict(p)
        for m in WORLDS:
            rs=x[m]["RS"]
            stats[m]["S2:"+rs["S2"]]+=1
            stats[m]["S2负:"+rs["S2负"]]+=1
            stats[m]["S3:"+rs["S3"]]+=1
            if x[m]["S1"]["S1"]=="实验提名财竞争" and rs["S2"]!="实验提名财竞争":
                stats[m]["S1有S2无"]+=1
            if rs["S2"]=="实验提名财竞争" and x[m]["S1"]["S1"]!="实验提名财竞争":
                stats[m]["S2有S1无"]+=1
        rows.append({"四柱":list(p),"模型":x})
    s2set={m:[r["四柱"] for r in rows if r["模型"][m]["RS"]["S2"]=="实验提名财竞争"] for m in WORLDS}
    s2nset={m:[r["四柱"] for r in rows if r["模型"][m]["RS"]["S2负"]=="实验忌财候选（身非旺月印有财）"] for m in WORLDS}
    s3set={m:[r["四柱"] for r in rows if r["模型"][m]["RS"]["S3"]=="财返吉试验（水多木漂）"] for m in WORLDS}
    lrows=[]
    labels_=[r for r in labels.run()["逐例"] if r["分组"] in ("A明确全局","A明确全局（旧R5补标签）","异本明确（暂校读）","新增明确（评注）")]
    for r in labels_:
        x=predict(r["四柱"])
        lrows.append({**r,"模型":x})
    endpoints=[]
    for ident,p,scope in [
        ("R14D-02","丁亥 戊申 壬申 丙午","评注弃印就财正端点"),
        ("C-YH-011","丁巳 戊申 壬子 戊申","旧旺标签月印有财"),
        ("H5-01","乙卯 癸未 辛酉 戊子","得地耐冲旺月印有财"),
        ("甲寅乙亥甲戌丙寅","甲寅 乙亥 甲戌 丙寅","S1提名S2不外（印本气1+透印0）"),
        ("A663","癸亥 癸亥 甲寅 甲子","印旺无财对照"),
        ("A661","戊戌 庚申 癸酉 庚申","官印两全印重"),
        ("A667","己卯 丁卯 丙辰 壬辰","官印两全财无锚"),
        ("A665","甲寅 庚午 戊戌 壬子","财冲印明确受损"),
        ("L693型-构造探针","甲子 丙子 甲申 戊辰","木日无根壬癸印+财锚（构造探针，非原典命例）")]:
        p4=p.split()
        assert len(p4)==4,(ident,p)
        endpoints.append({"id":ident,"四柱":p4,"口径":scope,"模型":predict(p4)})
    return {"去重":len(known),"统计":stats,"S2集":s2set,"S2负集":s2nset,"S3集":s3set,
            "逐例":lrows,"端点":endpoints,
            "依据":"L689/L699/L693正条件；L657/669/671/683/4429负条件；L2845明偏正未实现",
            "限制":"S2/S2负/S3为文本条件化的提名/忌候选，未定吉凶，不接严格模型；印重阈值2为操作化；构造探针命例不属于原典端点，只验证接口。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R15C_AUDIT_SAVED "+str(out))
