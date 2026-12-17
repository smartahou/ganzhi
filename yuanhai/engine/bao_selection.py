# -*- coding: utf-8 -*-
"""R8k1: Bao Fa follow-up checks for each eligible monthly hidden stem.

A follow-up relation is a question about a specific carrier, not a verdict.
The four textual checks are not a recursive cycle or a universal priority order.
"""
GROUPS = {
    "官": ("正官",), "杀": ("偏官",),
    "财": ("正财", "偏财"), "印": ("正印", "偏印"),
    "食神": ("食神",), "伤官": ("伤官",),
}
FOLLOW = {
    "官": ("财", "财生官", "YH-P-056/057"),
    "财": ("杀", "财生杀（须辨党杀）", "YH-P-057"),
    "杀": ("印", "杀生印（须辨转化）", "YH-P-056/057"),
    "印": ("官", "官生印", "YH-P-056/057"),
}


def inspect(month, positions):
    """Use the month branch's actual hidden stems and existing carrier records.

    Only direct month anchors. Visible matches require the same stem (not just
    same element or ten-god family). Six groups are textual; we do not supply
    extra follow-ups for 食神/伤官 which the two cited clauses do not specify.
    """
    def carriers(group):
        return [{"十神": god, **p} for god in GROUPS[group]
                for p in positions.get(god, [])]

    anchors, unclassified = [], []
    for h in month["hidden"]:
        stem, god = h["stem"], h["ten_god"]
        group = next((k for k, names in GROUPS.items() if god in names), None)
        revealed = [p["position"] for p in positions.get(god, [])
                    if p["where"] == "stem" and p["stem"] == stem]
        a = {"干": stem, "十神": god, "气位": h["qi"], "月支": month["branch"],
             "透出柱位": revealed, "资格": "结构候选，司权及实际取用待辨"}
        if group is None:
            unclassified.append(a)
            continue
        a["六格类别"] = group
        if group in FOLLOW:
            target, relation, evidence = FOLLOW[group]
            a["后查"] = {"类别": target, "关系": relation, "依据": evidence,
                         "具体载体": carriers(target), "作用": "待辨"}
        else:
            a["后查"] = {"类别": None, "作用": "两篇宝法未给该类后查规则"}
        # A wealth carrier may potentially support both officer and killer;
        # record shared objects, not two independent additive outcomes.
        if group in ("官", "杀", "财"):
            wealth, officers, killers = carriers("财"), carriers("官"), carriers("杀")
            if wealth and officers and killers:
                a["财的竞争对象"] = {"同一财载体": wealth, "官载体": officers,
                                     "杀载体": killers, "作用": "待辨"}
        anchors.append(a)
    # Closed-set inference within the literal monthly hidden-stem reading:
    # if every possible hidden stem maps to the same family, no choice of
    # hidden stem can change that family. This is not a choice of the stem.
    categories=sorted({a["六格类别"] for a in anchors})
    determined=categories[0] if len(categories)==1 and not unclassified else None
    if determined:
        verdict="月藏六格类别唯一"
    elif not categories:
        verdict="月藏无六格类别"
    else:
        verdict="月藏类别不唯一或兼非六格"
    adjudication={"状态":verdict,"唯一类别":determined,"六格类别集":categories,
                  "非六格藏干":[a["干"] for a in unclassified],
                  "实际取格":"欠定","依据":"A L1878/1880/1884/1888",
                  "限制":"仅封闭的月藏六格分类；不定司令、取用或外格，不排除月藏以外司令异文。"}
    return {"月令六格候选": anchors, "月藏非六格": unclassified,
            "月藏类别裁决":adjudication,
            "范围": "仅宝法月令读法；不排除外格、会局、从化等其他原文读法",
            "限制": "后查不是取格裁决，不递归循环，不以共存断成格或力量"}
