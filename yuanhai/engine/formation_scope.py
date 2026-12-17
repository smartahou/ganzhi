# -*- coding: utf-8 -*-
"""R11y: formation-implied hidden elements and phase scopes for five patterns.

No inference that a hidden element necessarily acts. A contradictory strict
absence reading is rejected only as a logical conjunction with a named gate.
"""
from . import canggan, relations

RULES = (
    ("曲直格","甲乙",("寅卯辰","亥卯未"),"金","土","M L276：不见庚辛，西方运忌；原局金气与岁运另辨"),
    ("炎上格","丙丁",("寅午戌","巳午未"),"水","金","M L257：水乡金地为忌，东方运喜；须身旺"),
    ("稼穑格","戊己",("辰戌丑未",),"木","水","M L270：原局水可为财；木克与东方及财运另辨"),
    ("从革格","庚辛",("巳酉丑","申酉戌"),"火","木","M L269：南方火运忌；金木间革异读"),
    ("润下格","壬癸",("申子辰","亥子丑"),"土","火","M L263–265：土官与土运忌，怕冲克，原局和阶段分开"),
)

def _element(stem):
    return relations.ELEM_OF_GAN[stem]

def formation_proof(group, control, wealth):
    implied = {e: [] for e in ("木","火","土","金","水")}
    for z in group:
        for stem in canggan.members_of(z):
            implied[_element(stem)].append(z+"藏"+stem)
    return {"所需支":group,"必有藏干五行":implied,
            "全藏无官杀可满足":not implied[control],
            "全藏无财可满足":not implied[wealth],
            "限制":"仅结构蕴含；可满足指该组必需支本身不矛盾，不保证其他柱无此元素。"}

def inspect_pillars(pillars, dayun=None, liunian=None):
    d=pillars[2][0]
    natal=list(zip(("年","月","日","时"),pillars))
    bs={p[1] for p in pillars}
    rows=[]
    for name,days,groups,control,wealth,source in RULES:
        if d not in days:
            continue
        for g in groups:
            if not set(g)<=bs:
                continue
            def observe(items):
                def carriers(e):
                    return [pos+"干"+p[0] for pos,p in items if _element(p[0])==e]+[
                        pos+"藏"+stem for pos,p in items for stem in canggan.members_of(p[1]) if _element(stem)==e]
                return {"官杀五行载体":carriers(control),"财五行载体":carriers(wealth),
                        "干五行":[pos+_element(p[0]) for pos,p in items],
                        "支五行":[pos+_element(canggan.HIDDEN[p[1]]["ben_qi"]) for pos,p in items]}
            rows.append({"格":name,"局":g,"依据":source,"结构证明":formation_proof(g,control,wealth),
                         "原局":observe(natal),
                         "岁运新入":{k:observe([(k,p)]) for k,p in (("大运",dayun),("流年",liunian)) if p},
                         "实际成破":"欠定","实际制化":"欠定"})
    return {"逐局":rows,"限制":"不以全藏无官杀或全藏无财通判五格；岁运新入不改变原局全字资格。"}

def inspect(chart,dayun=None,liunian=None):
    return inspect_pillars([p["ganzhi"] for p in chart["pillars"]],dayun,liunian)
