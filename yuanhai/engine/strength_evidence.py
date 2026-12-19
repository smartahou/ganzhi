# -*- coding: utf-8 -*-
"""R9b: independent evidence dimensions, no numerical strength verdict."""
from . import relations as rel, heju, changsheng, qi_tendency

WUHE = {frozenset(x) for x in ("甲己", "乙庚", "丙辛", "丁壬", "戊癸")}


def inspect(chart):
    pillars = chart["pillars"]
    dm = chart["day_master"]["stem"]
    elem = rel.ELEM_OF_GAN[dm]
    month = pillars[1]
    hj = heju.heju_profile(chart)
    nodes = []
    for i, p in enumerate(pillars):
        nodes.append({"id": p["position"]+"干", "柱": p["position"], "柱序": i,
                      "干": p["stem"], "位": "透干", "支": p["branch"],
                      "五行": p["stem_element"], "十神": p["stem_ten_god"]})
        for j, x in enumerate(p["hidden"]):
            nodes.append({"id": p["position"]+"藏"+str(j), "柱": p["position"], "柱序": i,
                          "干": x["stem"], "位": x["qi"], "支": p["branch"],
                          "五行": x["element"], "十神": x["ten_god"]})
    body = next(n for n in nodes if n["柱序"] == 2 and n["位"] == "透干")
    roots = []
    for n in nodes:
        if n["位"] == "透干" or n["五行"] != elem:
            continue
        p = n["柱序"]
        clashes = [{"柱": other["position"], "支": other["branch"],
                    "距离": abs(i-p)}
                   for i, other in enumerate(pillars) if i != p and
                   any({n["支"], other["branch"]} == set(pair) for pair in heju.LIUCHONG)]
        groups = [{"局": g["局"], "五行": g["五行"],
                   "对日主": rel.relation(g["五行"], elem), "旧无冲口径": g["成局"]}
                  for g in hj["三合"]+hj["三会"] if n["支"] in g["支"]]
        roots.append({**n, "同干": n["干"] == dm, "冲对象": clashes, "所属全字会局": groups,
                      "依托效力": "欠定"})
    # R10f: alternative root definitions are explicitly diagnostic, not
    # competing production verdicts. A clash flag is not a failed root.
    root_views = []
    for exact in (False, True):
        for omit_clashed in (False, True):
            selected = [r["id"] for r in roots if (not exact or r["同干"])
                        and (not omit_clashed or not r["冲对象"])]
            root_views.append({"认根范围": "仅同干" if exact else "同五行全藏",
                               "冲处理": "假设排除有结构冲对的根" if omit_clashed else "保留结构根",
                               "根载体ID": selected, "计数": len(selected),
                               "性质": "反事实口径，不裁实际依托"})
    for r in roots:
        r["日干在该支长生"] = changsheng.stage(dm, r["支"])[0]
        r["根干在该支长生"] = changsheng.stage(r["干"], r["支"])[0]
    # Keep physical occurrence IDs. A same-element neighbour is not a proof
    # that qi is available, and a potential restrainer does not erase a node.
    support = []
    for n in nodes:
        if n["id"] == body["id"] or rel.relation(n["五行"], elem) not in ("同", "生"):
            continue
        pressure = []
        for other in nodes:
            if other["id"] == n["id"] or other["id"] == body["id"]:
                continue
            ke = rel.relation(other["五行"], n["五行"]) == "克"
            he = (other["位"] == n["位"] == "透干" and
                  frozenset((other["干"], n["干"])) in WUHE)
            if ke or he:
                pressure.append({"对象": other["id"], "干": other["干"], "位": other["位"],
                                 "柱距": abs(other["柱序"]-n["柱序"]),
                                 "关系": (["克"] if ke else []) + (["干合"] if he else [])})
        support.append({"载体": n, "对日主": rel.relation(n["五行"], elem),
                        "柱距": abs(n["柱序"]-2), "竞争线索": pressure, "效力": "欠定"})
    me = rel.relation(month["branch_element"], elem)
    month_hidden = [{"干": x["stem"], "气位": x["qi"],
                     "对日主": rel.relation(x["element"], elem)} for x in month["hidden"]]
    return {"得时": {"月支": month["branch"], "月支五行对身": me,
                     "月藏关系": month_hidden,
                     "日干月支长生": changsheng.stage(dm, month["branch"])[0],
                     "日干日支长生": changsheng.stage(dm, pillars[2]["branch"])[0],
                     "月内时间": qi_tendency.month_depth(chart.get("calendar_ctx", {}).get("jie_ctx")),
                     "四季趋势": qi_tendency.seasonal_hypothesis(dm, month["branch"], changsheng.stage),
                     "得令效力": "欠定"},
            "得地": {"根载体": roots, "全藏无根": not roots,
                     "无本气根": not any(r["位"] == "本气" for r in roots),
                     "认根口径对照": root_views,
                     "注意": "冲或会局线索不自动删除根；同干和同五行不混同"},
            "得助": {"生扶载体": support, "注意": "柱距是位置事实，不是衰减系数；克合共见不等于有效"},
            "约束": ["YH-P-064 四柱无根，得时为旺；日干无气，遇劫为强。",
                     "YH-P-080 固用不如固本，花繁岂若根深。",
                     "YH-P-079 进气死不死，退气生不生。"],
            "综合旺衰": "欠定"}


def independent_strength_conditions(*, rootless=None, timely=None, no_qi=None, effective_peer=None,
                                    root_retained=None, root_deep=None):
    """Fixed A L2555/2557 and L4683: explicit conditional readings only.
    No chart-derived certainty of 得时, 无气, 劫 strength or actual root.
    """
    vals=(rootless,timely,no_qi,effective_peer,root_retained,root_deep)
    if any(v is not None and type(v) is not bool for v in vals):
        raise ValueError("expected bool or None")
    def match(*xs):return "前提不符" if False in xs else "条件支持" if all(x is True for x in xs) else "欠定"
    return {"无根得时旺":match(rootless,timely),"无气遇劫强":match(no_qi,effective_peer),
            "根深固本线索":match(root_retained,root_deep),
            "实际旺衰":"欠定","实际承受":"欠定",
            "依据":"固定A L2555/2557/4683",
            "限制":"旺、强、根深为不同原文命题；得时和实际劫助不能用存在直接代入；根深非全局旺的充分条件"}
