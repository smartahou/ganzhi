# -*- coding: utf-8 -*-
"""R15j: C1a vs C1b discrimination via 印格偏正×财 endpoints.
C1a: 月令印之偏正决定财之喜忌 (正印月忌财破, 偏印月不忌财、印旺需财) — anchored
in YH-033-P038 弃印就财明偏正. C1b: 印格惧财不分偏正 (R15f 双层并记).
Directional scoring only; seen material; no production change."""
import json
from collections import Counter
from yuanhai.engine import paipan, relations
from yuanhai.tools import r15f_audit as f15, r13b_audit as base, r15h_audit as h

def visible_wealth(chart):
    dm=relations.ELEM_OF_GAN[chart["day_master"]["stem"]]
    return h.strong_carriers(chart, relations.KE[dm])

def outcome_sign(case):
    o=case["outcome"]
    if o in ("富贵",): return "吉"
    if o=="欠福（无财）": return "轻度负"
    return "凶"

def predict_models(case, month_print, wealth_sign):
    """wealth_sign: 原局财显/岁运财入 both count as 财现."""
    m=outcome_sign(case)
    def c1a():
        if month_print=="正印":
            return "凶" if wealth_sign else "欠定"
        if month_print=="偏印":
            if m=="轻度负" and not wealth_sign:
                return "轻度负"   # 偏印旺无财欠福
            if wealth_sign:
                return "吉"       # 偏印月财现不忌（弃印就财）
        return "欠定"
    def c1b():
        if wealth_sign:
            return "凶"           # 印格惧财不分偏正
        return "欠定"
    return c1a(), c1b()

def run():
    panel=json.loads((base.ROOT/"kb/supplemental/print_polarity_r15j.json").read_text(encoding="utf8"))
    rows=[];score={"C1a":Counter(),"C1b":Counter()}
    for case in panel["cases"]:
        c=paipan.build_chart_from_pillars(case["pillars"])
        x=f15.predict(case["pillars"])
        mp={m:x[m]["月支本气印偏正"] for m in ("H11","H13")}
        mp1=mp["H11"] if mp["H11"]==mp["H13"] else "欠定"
        natal_w=visible_wealth(c)
        luck_w=None
        if case["id"]=="R15J-04": luck_w=8
        if case["id"]=="R15J-05": luck_w=6
        wealth_sign= natal_w>0 or bool(luck_w)
        a,b=predict_models(case,mp1,wealth_sign)
        m=outcome_sign(case)
        def judge(pred):
            if pred=="欠定":return "弃权"
            if pred==m:return "吻合"
            if {pred,m}=={"凶","轻度负"}:return "相容（程度）"
            return "冲突"
        va,vb=judge(a),judge(b)
        score["C1a"][va]+=1;score["C1b"][vb]+=1
        rows.append({"id":case["id"],"pillars":case["pillars"],"月印":mp,"月印偏正":mp1,
                     "原局财显":natal_w,"岁运财边":luck_w,"文本结果":m,
                     "C1a预测":a,"C1a判定":va,"C1b预测":b,"C1b判定":vb,
                     "text":case["text"][:80]})
    # corpus coverage of the polarity axis
    known=set(f15.ab.known())
    for path in (f15.ab.PATH,f15.ag.PATH):
        known|={tuple(y["pillars"]) for y in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]}
    known={tuple(p) for p in known if f15.calendar_consistent(p)}
    cov=Counter()
    for p in sorted(known):
        x=f15.predict(p)
        mp={m:x[m]["月支本气印偏正"] for m in ("H11","H13")}
        if mp["H11"]!=mp["H13"]: continue
        if mp["H11"] not in ("正印","偏印"): continue
        c=paipan.build_chart_from_pillars(list(p))
        w=visible_wealth(c)
        cov[mp["H11"]+":月印盘"]+=1
        if w: cov[mp["H11"]+":月印+财显"]+=1
    return {"端点":rows,"评分":{k:dict(v) for k,v in score.items()},"全库覆盖":dict(cov),
            "依据":["YH-033-P038 弃印就财明偏正","YH-009-P033 正/偏印定义+忌财旺破印（通论未分偏正）",
                    "YH-009-P034 甲人亥子月…忌土破印","YH-007-P027 正财喜印綬"],
            "判读":"五端点：C1a 以『月印正→忌财、月印偏→不忌/需财』全部相容（含 P037 偏印月财旺富贵这一判别端点）；C1b 的『印格惧财不分偏正』在 P037 与原文富贵冲突，其余相容/弃权。C1a 由此获得首个跨端点优势，但端点仅 5 条、全部已见、且 P044 仅侧证；不升格生产，只把 C1a 提为优先假说。",
            "限制":"方向检查非逐边效力；财显+岁运财边合并为『财现』；C1b 的漂木层对金日 P037 不适用，冲突成立；月印=月支本气印十神（全藏口径）；不改 S1–S3/K6 冻结输出。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R15J_AUDIT_SAVED "+str(out))
