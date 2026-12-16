# -*- coding: utf-8 -*-
"""R8m2: distinguish a natal hidden stem from its later appearance.

YH-P-059 explicitly requires a natal 忌; this module does not establish 忌.
"""
# Conditional damage relations from the prior protection rules, not from the
# reveal sentence itself. These groups are deliberately narrower than "all bad".
THREATS = {
    "官": ("伤官",),
    "财": ("比肩", "劫财"),
    "印": ("正财", "偏财"),
    "食神": ("偏印",),
}


def inspect(positions, sources, anchors, day_stem):
    """Find exact-stem revelations; also separate same-element/polarity cases."""
    # profile excludes the day stem from non-self visible carriers; do not
    # falsely report a stem already present as day master as a new revelation.
    visible = {day_stem}
    visible.update(p["stem"] for ps in positions.values() for p in ps
                   if p["where"] == "stem")
    out = []
    for god, ps in positions.items():
        for stem in dict.fromkeys(p["stem"] for p in ps if p["where"] == "hidden"):
            hidden = [dict(p) for p in ps if p["where"] == "hidden" and p["stem"] == stem]
            potential = [dict(a) for a in anchors if god in THREATS.get(a["六格类别"], ())]
            for src in sources:
                hits = [dict(p) for p in src["载体"] if p["干"] == stem]
                if not hits:
                    continue
                if any(p["位"] == "透干" for p in hits):
                    kind = "原已透干而重见" if stem in visible else "原藏未透、现阶段透干"
                else:
                    kind = "同干仍藏，未构成透干"
                out.append({"干": stem, "十神": god, "原局藏干": hidden,
                            "原局已明现": stem in visible, "阶段": src["阶段"],
                            "干支": src["干支"], "阶段载体": hits, "事实": kind,
                            "忌物候选对象": potential,
                            "原文运透口径": src["阶段"] == "大运" and kind == "原藏未透、现阶段透干",
                            "结论": "是否为忌及实际致病均欠定"})
    return {"记录": out, "依据": "YH-P-059",
            "限制": "同干精确匹配是推导口径；流年透出另列，不冒充大运；未把同类五行或所有藏干判成忌"}
