# -*- coding: utf-8 -*-
"""R11l: frozen local textual effect labels, scoped occurrence selectors."""
import json
from pathlib import Path
from yuanhai.engine import paipan, shishen_profile, phase_effects, effect_counterfactual, relations
from yuanhai.tools import r11e_autonomy_audit as autonomy
ROOT=Path(__file__).resolve().parents[1]
# Selector is (position, stem, where); a tuple of selectors denotes a set.
def n(pos,stem,where="stem"):
    return (pos,stem,where)
BODY=(n("日","*", "stem"),)
# Each claim is existential over its explicitly identified candidate set,
# except the negative complete-block projection. No individual positive
# is assigned to every member of a group.
DESIGN=(
 ("E01","C-YH-009",608,"喜得丙子合辛丑之杀",None,None,"合杀",(n("时","丙"),),(n("年","辛"),),"有作用","明确合，不等于杀已不攻身"),
 ("E02","C-YH-013",712,"壬水伤其丙火",None,None,"偏印夺食",(n("时","壬"),),(n("月","丙"),),"有作用","明确损伤，不标食神下游完全失效"),
 ("E03","C-YH-024",460,"并透出丙丁火，生其月中之戊土",None,None,"食神生财",(n("时","丙"),),(n("月","戊","hidden"),),"有作用","同句两枚火分别点名"),
 ("E04","C-YH-024",460,"并透出丙丁火，生其月中之戊土",None,None,"伤官生财",(n("月","丁"),),(n("月","戊","hidden"),),"有作用","同句两枚火分别点名"),
 ("E05","C-YH-024",460,"壬戌运有壬剋丙","壬戌",None,"偏印夺食",(n("大运","壬"),),(n("时","丙"),),"有作用","明确克，不额外推定全部功能"),
 ("E06","C-YH-024",460,"则火不能生甲木之土财也","壬戌",None,"食神生财",(n("时","丙"),),(n("月","戊","hidden"),),"无作用（强读投影）","同段与L704甲壬丙土财完全阻断强读；具体月戊为投影，非独立明言"),
 ("E07","C-YH-018",1022,"其二子之水为财，剋丁火生气",None,None,"财克印",(n("年","癸","hidden"),n("日","癸","hidden")),(n("时","丁"),),"有作用","两子组至少一边，不分配各自效力"),
 ("E08","C-YH-018",1022,"反生月中七杀",None,None,"财生杀",(n("年","癸","hidden"),n("日","癸","hidden")),(n("月","甲","hidden"),),"有作用","两子组至少一边"),
 ("E09","C-YH-018",1022,"七杀来剋身",None,None,"杀攻身",(n("月","甲","hidden"),),BODY,"有作用","上文月中七杀"),
 ("E10","C-YH-017",756,"壬水剋火印","辛卯","壬辰","财克印",(n("流年","壬"),),(n("月","丁","hidden"),n("日","丁","hidden")),"有作用","两午印组至少一边"),
 ("E11","C-YH-017",756,"缘水生木剋身也","辛卯","壬辰","财生杀",(n("流年","壬"),),(n("时","甲"),),"有作用（语境投影）","原文时坐甲七杀，未逐边点名"),
 ("E12","C-YH-010",610,"又无制伏",None,None,"食伤制杀",None,None,"无制伏（全局）","非每条克边完全失效，另列不进二值分母"),
 ("E13","C-YH-013",712,"壬水伤其丙火",None,None,"食神生财",(n("月","丙"),),None,"未知","损伤不是全部生财失效，不进二值分母"),
)

def run():
    db={c["id"]:c["pillars"] for c in json.loads((ROOT/"kb/cases/cases.json").read_text(encoding="utf-8"))["cases"]}
    raw=(ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf-8").splitlines()
    rows=[]
    models=("存在即有效","源透干即有效","源有同类根即有效","月支生同源即有效","生产无假设")
    for ident,cid,line,anchor,dy,yr,relation,src,dst,label,scope in DESIGN:
        assert anchor in raw[line-1],ident
        p=db[cid];c=paipan.build_chart_from_pillars(p)
        g=phase_effects.phase_graph(c,shishen_profile.build_profile(c),dy,yr)
        ns={x["id"]:x for x in g["载体"]}
        def match(x,selectors):
            return selectors is None or any(x["position"]==pos and (stem=="*" or x["stem"]==stem) and x["where"]==where
                                            for pos,stem,where in selectors)
        edges=[e for e in g["潜在关系"] if e["关系"]==relation and match(ns[e["源"]],src) and match(ns[e["目标"]],dst)]
        assert edges,ident
        ev=effect_counterfactual.evaluate(g)
        # No label or text state is passed to the engine. Candidate filters
        # are tested as intentionally naive binary efficacy hypotheses.
        def rooted(x):
            return any(y["where"]=="hidden" and relations.ELEM_OF_GAN[x["stem"]]==relations.ELEM_OF_GAN[y["stem"]] for y in ns.values())
        def month(x):
            return relations.relation(c["pillars"][1]["branch_element"],relations.ELEM_OF_GAN[x["stem"]]) in ("生","同")
        rules=[lambda x:True,lambda x:x["where"]=="stem",rooted,month]
        preds={m:"有作用" if any(f(ns[e["源"]]) for e in edges) else "无作用" for m,f in zip(models,rules)}
        preds[models[-1]]="欠定" if not ev["改变的边"] else "异常"
        rows.append({"id":ident,"命例":cid,"四柱":p,"岁运":[dy,yr],"原文行":line,"锚点":anchor,
                     "标签":label,"范围":scope,"候选边":[{"源":ns[e["源"]],"目标":ns[e["目标"]],"关系":e["关系"]} for e in edges],
                     "预测":preds})
    strict=[r for r in rows if r["标签"]=="有作用"]
    sensitivity=strict+[r for r in rows if r["id"]=="E06"]
    def score(rs):
        return {m:{"作答":sum(r["预测"][m]!="欠定" for r in rs),
                   "吻合":sum(r["预测"][m]==("无作用" if r["id"]=="E06" else "有作用") for r in rs),
                   "相反":[r["id"] for r in rs if r["预测"][m] not in ("欠定","无作用" if r["id"]=="E06" else "有作用")],
                   "欠定":sum(r["预测"][m]=="欠定" for r in rs)} for m in models}
    a=autonomy.run(autonomy.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
    return {"记录":rows,"明确正例":score(strict),"含强读负例敏感性":score(sensitivity),
            "生产自主覆盖":a["总体"],"限制":"已知原典局部文本标签，非独立验证；无制伏不等于全部克边无效，损伤不等于下游失效。存在性筛选非效力模型，负例仅强读投影。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
