# -*- coding: utf-8 -*-
"""R9l: source-conditioned generation, restraint and drainage.

The relation is a structural direction; the affected object and qualitative
consequence are distinct. No strength predicates are inferred from counts.
"""
from . import relations as rel

# Each row: producer/subject, partner, qualitative premise, affected party,
# original consequence. T1 is stored in control direction.
ROWS = (
    ("T1","火","金","金旺","金","金旺得火，方成器皿"),
    ("T1","水","火","火旺","火","火旺得水，方成相济"),
    ("T1","土","水","水旺","水","水旺得土，方成池沼"),
    ("T1","木","土","土旺","土","土旺得木，方能疏通"),
    ("T1","金","木","木旺","木","木旺得金，方成栋樑"),
    ("T2","土","金","土多","金","金赖土生，土多金埋"),
    ("T2","火","土","火多","土","土赖火生，火多土焦"),
    ("T2","木","火","木多","火","火赖木生，木多火炽"),
    ("T2","水","木","水多","木","木赖水生，水多木漂"),
    ("T2","金","水","金多","水","水赖金生，金多水浊"),
    ("T3","金","水","水多","金","金能生水，水多金沉"),
    ("T3","水","木","木盛","水","水能生木，木盛水缩"),
    ("T3","木","火","火多","木","木能生火，火多木焚"),
    ("T3","火","土","土多","火","火能生土，土多火埋"),
    ("T3","土","金","金多","土","土能生金，金多土变"),
    ("T6","金","水","金强","金","强金得水，方挫其锋"),
    ("T6","水","木","水强","水","强水得木，方泄其势"),
    ("T6","木","火","木强","木","强木得火，方化其顽"),
    ("T6","火","土","火强","火","强火得土，方止其燄"),
    ("T6","土","金","土强","土","强土得金，方制其害"),
)
MEANING = {
    "T1":"旺者受制成用描述",
    "T2":"生者过多，受生方反受损描述",
    "T3":"受生者过多或盛，生者反受损描述",
    "T6":"强者得泄，缓其势描述",
}


def evaluate(source, target, *, facts=(), denied=(), interaction=None):
    if interaction is not None and type(interaction) is not bool:
        raise ValueError("interaction must be bool or None")
    direction = rel.relation(source,target)
    if source not in rel.WUXING or target not in rel.WUXING or direction not in ("生","克"):
        raise ValueError("requires a directed generation or control pair")
    facts, denied = set(facts), set(denied)
    if facts & denied:
        raise ValueError("contradictory predicate")
    rows = []
    for template,a,b,pred,affected,quote in ROWS:
        if (a,b)!=(source,target):
            continue
        state = ("前提不满足" if interaction is False or pred in denied else
                 "条件匹配（假设）" if interaction is True and pred in facts else "欠定")
        rows.append({"模板":template,"前提":pred,"影响对象":affected,
                     "描述":MEANING[template],"原文":quote,"依据":"YH-P-003",
                     "条件状态":state})
    return {"结构方向":[source,target],"关系":direction,"规则":rows,
            "实际效力":"欠定","实际喜忌":"欠定",
            "限制":"多、盛、强、旺保持各自谓词；成用不等于增力；反伤不等于改写生克骨架。"}


def inspect(chart):
    counts=chart["wuxing"]["raw_counts"]
    pairs=[evaluate(a,b) for a,b in list(rel.SHENG.items())+list(rel.KE.items())
           if counts[a]>0 and counts[b]>0]
    legacy=chart.get("zhihua_candidates",[])
    return {"结构共存条件":pairs,
            "旧计数触发": [{**c,"双方载体存在": counts[c["center"]]>0 and counts[c["agent"]]>0,
                           "作用资格":"未证","实际效力":"欠定"} for c in legacy],
            "限制":"旧阈值候选保留供比较；本层仅检索双方存在的条件句，不由存在、数量或同一元素标签推出实际生克效力。"}
