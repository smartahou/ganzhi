# -*- coding: utf-8 -*-
"""R16d: luck-layer comparison for the 食伤克官 shadow class.
A460 (YH-007-P038) six-stage narrative, seen development material."""
import json
from yuanhai.engine import paipan, experimental_r16 as r16
from yuanhai.tools import r13b_audit as base

CHART=["戊子","丁巳","甲辰","丙寅"]
STAGES=[
    ("戊午","财厚（早期吉）","非凶",None),
    ("己未","财厚（早期吉）","非凶",None),
    ("庚申","及至庚申辛酉西方见官，故凡事费力","凶",None),
    ("辛酉","凡事费力","凶",None),
    ("壬戌","壬剋丙……失官去财，死丧合家","凶",None),
    ("癸亥","稍可安逸","非凶",None),
]

def run():
    c=paipan.build_chart_from_pillars(CHART)
    natal=r16.shadow_edges(c)
    n0=sum(1 for e in natal["影子边"] if e["边"]=="食伤克官候选(影子)")
    rows=[];agree=0;conflict=0
    for gz,text,side,_ in STAGES:
        s=r16.luck_shadow_scan(c,dayun=gz)
        pairs=s["剋官对"]
        fresh=[e for e in pairs if e["新入"]]
        has=len(pairs)>0
        # hypothesis: a 剋官 shadow pair entering the phase accompanies 凶 side;
        # absence is abstention (not 非凶 evidence).
        verdict=("吻合" if (side=="凶" and has) else
                 "保守弃权" if (side=="凶" and not has) else
                 "一致（非凶且无对）" if (side=="非凶" and not has)
                 else "冲突（非凶阶段出现剋官对）")
        agree+=verdict=="吻合";conflict+=verdict.startswith("冲突")
        rows.append({"大运":gz,"文本":text,"文本侧":side,"剋官对数":len(pairs),
                     "新入":len(fresh),"判定":verdict})
    return {"命例":"A460 YH-007-P038","四柱":CHART,"原局剋官对":n0,"阶段":rows,
            "吻合":agree,"冲突":conflict,
            "判读":"原局0对（R16c已证）；辛酉/壬戌两阶段新入剋官影子对，与文本「见官费力」「死丧合家」同侧；"
                   "庚申虽文本归凶但庚为杀非正官，该类边不覆盖（影子层保守，不误报但漏报杀层）；"
                   "戊午己未癸亥无对亦无冲突。",
            "限制":"单命例、已见、阶段并见不等于先后；不把缺边当吉；杀层（食伤制杀/杀攻身）走生产边类，"
                   "与本影子层不合并；文本「见官」为泛称，庚申归类存在原典歧义。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R16D_AUDIT_SAVED "+str(out))
