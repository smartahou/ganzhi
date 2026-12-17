# -*- coding: utf-8 -*-
"""R11j: fixed-text phase direction experiment; direction is not net strength."""
import json
from pathlib import Path
from yuanhai.engine import body_phase_direction as direction, relations
from yuanhai.tools import r11e_autonomy_audit as autonomy

ROOT=Path(__file__).resolve().parents[1]
VIEWS=("透干方向","支本气方向","干支本气方向","全藏方向")
# Distinguish three direction descriptions from actual before/after outcomes.
DESIGN=(
 ("C-YH-007",456,"运行西方金乡，身弱太甚","丙","申酉戌",None,"耗泄制","身弱加重，方位而非精确运柱"),
 ("C-YH-012",710,"幼年行南方运，赖火生土，身犹旺","己","巳午未",None,"扶","维持身旺，方位而非精确运柱"),
 ("C-YH-024",460,"入癸亥身旺运","甲",None,"癸亥","扶","原文运类，不证明由弱转旺"),
 ("C-YH-012",710,"岁运癸亥","己",None,"癸亥","耗泄制","生杀坏印语境，乙巳运并见，非净强弱"),
 ("C-YH-017",756,"壬水剋火印","戊",None,"壬辰","耗泄制","特指财坏印生杀，不等于该岁所有载体均为压力"),
)

def possible_phases(branches):
    return [s+b for b in branches for i,s in enumerate(relations.GAN)
            if i%2==relations.ZHI.index(b)%2]

def run():
    raw=(ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf-8").splitlines()
    rows=[]
    for cid,line,anchor,day,branches,gz,label,scope in DESIGN:
        assert anchor in raw[line-1], (cid,line,anchor)
        phases=[gz] if gz else possible_phases(branches)
        records=[direction.inspect(day,g) for g in phases]
        scores={k:{"吻合":sum(r[k]==label for r in records),
                   "相反":sum(r[k] in ("扶","耗泄制") and r[k]!=label for r in records),
                   "混合":sum(r[k]=="混合" for r in records)} for k in VIEWS}
        rows.append({"id":cid,"原文行":line,"锚点":anchor,"标签":label,"范围":scope,
                     "候选运柱数":len(phases),"候选运柱":phases,"分口径":scores,
                     "逐柱":records})
    # A 15-way direction enumeration is one textual case, not 15 observations.
    exact=[r for r in rows if r["候选运柱数"]==1]
    exact_score={k:{f:sum(r["分口径"][k][f] for r in exact)
                    for f in ("吻合","相反","混合")} for k in VIEWS}
    comparisons=[
        {"id":"C-YH-024","范围":"原典明确前后运；壬戌夺食、癸亥身旺运，不把前运定为全局身弱",
         **direction.compare("甲","壬戌","癸亥")},
        {"id":"C-YH-012","范围":"乙巳大运与癸亥流年是并见层，非时间先后；只比较各层方向，禁止解释为转运",
         "大运":direction.inspect("己","乙巳"),"流年":direction.inspect("己","癸亥")}
    ]
    a=autonomy.run(autonomy.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
    return {"原文五段":rows,"明确运岁三段方向吻合":exact_score,"阶段对照":comparisons,
            "生产自主覆盖":a["总体"],
            "限制":"方向标签是原文局部角色或运类，不是实际整体强弱标签。方向枚举仅可达候选，不是历史运柱或独立样本；比较不注入原判到引擎。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
