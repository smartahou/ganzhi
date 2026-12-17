# -*- coding: utf-8 -*-
"""R12n: source-negative challenge inventory, retaining ambiguity.

No outcome inferred from the historical anecdotes; text reproduction only.
"""
from pathlib import Path
from yuanhai.engine import paipan, efficacy_hypotheses as hyp
from yuanhai.tools import r12b_text_effect_audit as old
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT=Path(__file__).resolve().parents[1]
# These are deliberately different negative meanings, not a binary label set.
CASES=(
 ("N-A01",456,"不能胜其财","庚申 乙酉 丙申 丙申","西方运（未定运柱）","任财不足"),
 ("N-A02",663,"无财星相助","癸亥 癸亥 甲寅 甲子","原局","无所述财助"),
 ("N-A03",665,"财能冲印","甲寅 庚午 戊戌 壬子","原局","财伤印正向"),
 ("N-A04",667,"庚申破印","己卯 丁卯 丙辰 壬辰","癸亥运庚申年","财伤印正向"),
 ("N-A05",710,"赖火生土","丁未 丁未 己亥 丁卯","南方运（未定运柱）","火生土正向"),
 ("N-A06",758,"时上己巳破印","癸未 乙卯 甲子 己巳","原局","财伤印正向"),
)
def run():
    raw=(ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    rows=[]
    for ident,line,anchor,ps,phase,label in CASES:
        assert anchor in raw[line-1],ident
        p=ps.split(); assert calendar_consistent(p),ident
        chart=paipan.build_chart_from_pillars(p)
        g=old.graph(p,"癸亥" if ident=="N-A04" else None,"庚申" if ident=="N-A04" else None)
        row={"ID":ident,"四柱":p,"原文行":line,"锚点":anchor,"阶段":phase,"标签类型":label}
        if ident=="N-A01":
            row["财耗身候选"]=old.select(g,"财耗身",lambda s,t:True)
            row["判读"]="不能任财不等于财耗身失效；西方运未精确，不赋具体作用状态"
        elif ident=="N-A02":
            row["全藏财载体"]=[n for n in g["载体"] if n["十神"] in ("正财","偏财")]
            row["判读"]="相助缺失不等于全藏无财；不赋全部财生官失效"
        elif ident=="N-A05":
            row["印生身候选"]=old.select(g,"印生身",lambda s,t:s["stem"] in "丙丁")
            row["判读"]="南方运未定，不把阶段正向作用回填原局"
        else:
            if ident=="N-A03":
                pred=lambda s,t:s["position"]=="时" and s["stem"] in "壬癸" and t["stem"]=="丁"
            elif ident=="N-A04":
                pred=lambda s,t:s["position"]=="流年" and s["stem"]=="庚" and t["stem"]=="乙" and t["where"]=="hidden" and t["position"] in ("年","月")
            else:
                pred=lambda s,t:s["position"]=="时" and s["stem"]=="己" and s["where"]=="stem" and t["stem"]=="癸"
            es=old.select(g,"财克印",pred)
            assert es,ident
            row["集合正例"]=es
            row["模型命中"]={m:bool(set(edges)&set(map(tuple,es))) for m,edges in hyp.inspect(chart,g).items()}
            row["判读"]="指定集合至少一边有效；不等于所有印生身失效"
        rows.append(row)
    positive=[r for r in rows if "集合正例" in r]
    return {"记录":len(rows),"明确阶段集合正例":len(positive),
            "原文功能不足或缺失":sum(r["标签类型"] in ("任财不足","无所述财助") for r in rows),
            "未定运柱正向语境":sum(r["ID"]=="N-A05" for r in rows),
            "可确认完整失效标签":0,
            "模型正例命中":{m:sum(r["模型命中"][m] for r in positive) for m in hyp.MODELS},
            "逐例":rows,"限制":"固定A既有电子文本；有旧库重复，非新独立历史命例。正向集合与功能不足单列，不把未标注边当负例。"}
def sensitivity():
    """Revisit R12d qualitative negatives as explicitly stronger projections.
    They do not belong to the strict negative label denominator."""
    specs=(
        ("R12D-01","戊辰 戊午 庚辰 丁丑","财生官","乙","丁","L315 官无生意"),
        ("R12D-11","癸未 己未 丙戌 己丑","印生身","乙","丙","L385 无木成其火"),
        ("R12D-02","丁丑 壬子 壬申 辛丑","官克身","己","壬","L428 无土止"),
    )
    rows=[]
    for ident,p,relation,src,dst,anchor in specs:
        p=p.split();chart=paipan.build_chart_from_pillars(p);g=old.graph(p)
        es=old.select(g,relation,lambda a,b:a["stem"]==src and b["stem"]==dst)
        assert es,ident
        predictions=hyp.inspect(chart,g)
        rows.append({"ID":ident,"原文定位":"评注五行元理消息赋 "+anchor,
                     "强读范围":es,"类别":"假设全部指定边失效（非严格标签）",
                     "结构模型冲突":{m:bool(set(edges)&set(map(tuple,es))) for m,edges in predictions.items()}})
    return {"强读投影数":len(rows),"模型冲突":{m:sum(r["结构模型冲突"][m] for r in rows) for m in hyp.MODELS},
            "逐例":rows,"限制":"非全藏无财、无木、无土；不足以推出逐边全失效。此处仅检验额外强读的敏感性，第三例只投影己官，不穷尽土的制水作用。"}

def library():
    import json
    from collections import Counter
    from yuanhai.tools import r12a_joint_audit as prior,r12d_quality_audit as q,r12e_strength_audit as s
    from yuanhai.engine import efficacy_limits as lim
    seen=set(); counts=Counter(); hits=Counter(); total=0; any_hit=0
    for _,path in prior.BASE+(("R11x",prior.EXTRA),("R12d",q.PATH),("R12e",s.PATH)):
        for c in json.loads((ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or (path==q.PATH and not calendar_consistent(p)):
                continue
            seen.add(tuple(p)); chart=paipan.build_chart_from_pillars(p);g=old.graph(p)
            rows=lim.inspect(chart,g); total+=len(rows); any_hit+=bool(rows)
            counts.update(r["规则"] for r in rows);hits.update({r["规则"] for r in rows})
    return {"盘数":len(seen),"命中盘":any_hit,"规则实例":total,"分规则实例":dict(counts),"分规则命中盘":dict(hits),
            "限制":"仅结构适用范围，不输入形象条件，不宣称任何实际效力。"}

if __name__=="__main__":
    import json
    print(json.dumps({"文本":run(),"全库":library(),"强读敏感性":sensitivity()},ensure_ascii=False,indent=2))
