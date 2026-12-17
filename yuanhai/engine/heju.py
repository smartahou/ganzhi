# -*- coding: utf-8 -*-
"""刑冲会合判据（YH-A-025，依据明本《刻京台增补渊海子平大全》卷一「诸家起例」）。

原典（M 卷一）：
- 结成局：寅午戌结火局，巳酉丑会金局，亥卯未会木局，申子辰会水局。
- 十二支相合：子丑、寅亥、卯戌、辰酉、巳申、午未。
- 十二支相冲：子午、丑未、寅申、卯酉、辰戌、巳亥。
- 三刑杀：寅刑巳、巳刑申、申刑寅（无恩）；丑戌未（恃势）；子卯（无礼）；辰午酉亥自刑。
- 穿心六害：丑午、子未、寅巳、卯辰、申亥、酉戌。

纪律：本模块只用 M 卷一明文判据；三合只认「三字全」之结成局，半合/拱合标『待考』不下确定结论；
      六合化气五行属推导，单独标注，不与「相合」本身混同。
"""
from . import relations

SANHE = {
    ("寅", "午", "戌"): "火",
    ("巳", "酉", "丑"): "金",
    ("亥", "卯", "未"): "木",
    ("申", "子", "辰"): "水",
}

# 三会方局（M 卷五外格：寅卯辰木、巳午未火、申酉戌金、亥子丑水）
SANHUI = {
    ("寅", "卯", "辰"): "木",
    ("巳", "午", "未"): "火",
    ("申", "酉", "戌"): "金",
    ("亥", "子", "丑"): "水",
}

LIUHE = [("子", "丑"), ("寅", "亥"), ("卯", "戌"), ("辰", "酉"), ("巳", "申"), ("午", "未")]
LIUHE_HUA = {("子", "丑"): "土", ("寅", "亥"): "木", ("卯", "戌"): "火",
             ("辰", "酉"): "金", ("巳", "申"): "水", ("午", "未"): "土"}

LIUCHONG = [("子", "午"), ("丑", "未"), ("寅", "申"), ("卯", "酉"), ("辰", "戌"), ("巳", "亥")]

# 三刑（M 文有讹，取通行三类 + 自刑，标为整理）
SANXING = [
    ({"寅", "巳", "申"}, "无恩之刑"),
    ({"丑", "戌", "未"}, "恃势之刑"),
    ({"子", "卯"}, "无礼之刑"),
]
ZIXING = {"辰", "午", "酉", "亥"}  # 自刑（M：辰刑午午刑亥等文讹，取通行自刑支）

LIUHAI = [("子", "未"), ("丑", "午"), ("寅", "巳"), ("卯", "辰"), ("申", "亥"), ("酉", "戌")]


def _pillar_branches(chart, extra_zhi=None):
    zhi = [p["branch"] for p in chart["pillars"]]
    if extra_zhi:
        zhi += list(extra_zhi)
    return zhi


def detect_sanhe(chart, extra_zhi=None):
    """三合「结成局」：三字全者成立。返回 [{局,五行,支,成立,成局,受破}]；
    成局：三字全且局内支未被六冲克破（受破义）。缺字者入 half_pending。"""
    zhi = _pillar_branches(chart, extra_zhi)
    present = set(zhi)
    chong_branches = set()
    for a, b in LIUCHONG:
        if a in present and b in present:
            chong_branches.update((a, b))
    out = []
    for triad, elem in SANHE.items():
        if all(b in present for b in triad):
            broken = [b for b in triad if b in chong_branches]
            out.append({"局": "".join(triad) + "局", "五行": elem,
                        "支": [b for b in triad if zhi.count(b) > 0], "成立": True,
                        "成局": not broken, "受破": ("被冲(" + "、".join(broken) + ")") if broken else "",
                        "全字齐": True, "旧无冲口径": not broken, "结构受冲支": broken,
                        "实际成局": "欠定", "实际破局": "欠定", "实际化气": "欠定"})
    return out


def detect_sanhui(chart, extra_zhi=None):
    """三会方局：三字全者成立；同样区分成局/受破。"""
    zhi = _pillar_branches(chart, extra_zhi)
    present = set(zhi)
    chong_branches = set()
    for a, b in LIUCHONG:
        if a in present and b in present:
            chong_branches.update((a, b))
    out = []
    for triad, elem in SANHUI.items():
        if all(b in present for b in triad):
            broken = [b for b in triad if b in chong_branches]
            out.append({"局": "".join(triad) + "会", "五行": elem,
                        "支": [b for b in triad if zhi.count(b) > 0], "成立": True,
                        "成局": not broken, "受破": ("被冲(" + "、".join(broken) + ")") if broken else "",
                        "全字齐": True, "旧无冲口径": not broken, "结构受冲支": broken,
                        "实际成局": "欠定", "实际破局": "欠定", "实际化气": "欠定"})
    return out


def detect_sanhe_pending(chart, extra_zhi=None):
    """半合/拱合：两字在、缺一字者，列『待考』（M 只给结成局，半合不下确定结论）。"""
    zhi = _pillar_branches(chart, extra_zhi)
    present = set(zhi)
    pend = []
    for triad, elem in SANHE.items():
        have = [b for b in triad if b in present]
        if len(have) == 2:
            pend.append({"近似": "".join(have) + "（缺" + "".join(b for b in triad if b not in present) + "）",
                         "五行": elem, "状态": "半合/拱合待考"})
    return pend


def detect_liuhe(chart, extra_zhi=None):
    zhi = _pillar_branches(chart, extra_zhi)
    out = []
    for a, b in LIUHE:
        if a in zhi and b in zhi:
            out.append({"合": a + b, "化": LIUHE_HUA.get((a, b), "—"), "化属推导": True})
    return out


def detect_liuchong(chart, extra_zhi=None):
    zhi = _pillar_branches(chart, extra_zhi)
    return [{"冲": a + b} for a, b in LIUCHONG if a in zhi and b in zhi]


def detect_xing(chart, extra_zhi=None):
    zhi = _pillar_branches(chart, extra_zhi)
    present = set(zhi)
    out = []
    for group, name in SANXING:
        hit = group & present
        if len(hit) == len(group) and len(group) > 1:
            out.append({"刑": "".join(sorted(hit)), "名": name})
        elif len(hit) >= 2 and len(group) == 2:
            out.append({"刑": "".join(sorted(hit)), "名": name})
    zx = [b for b in ZIXING if zhi.count(b) >= 2]
    if zx:
        out.append({"刑": "、".join(zx), "名": "自刑"})
    return out


def detect_hai(chart, extra_zhi=None):
    zhi = _pillar_branches(chart, extra_zhi)
    return [{"害": a + b} for a, b in LIUHAI if a in zhi and b in zhi]


def inspect_clash_scope(chart, extra_zhi=None):
    """Occurrence-level clash/group overlap. Do not decide effectiveness.

    Extra branches have distinct ordinal IDs; this API does not know whether
    they represent 大运 or 流年, and cannot infer chronological succession.
    """
    nodes = [{"id": i, "柱": p.get("position", ("年", "月", "日", "时")[i]),
              "支": p["branch"]} for i, p in enumerate(chart["pillars"])]
    nodes += [{"id": len(chart["pillars"]) + i, "柱": "外加支" + str(i+1), "支": b}
              for i, b in enumerate(extra_zhi or [])]
    clashes = []
    for i, a in enumerate(nodes):
        for b in nodes[i+1:]:
            if any({a["支"], b["支"]} == set(pair) for pair in LIUCHONG):
                clashes.append({"两载体": [a["id"], b["id"]], "冲": a["支"]+b["支"],
                                "实际冲效力": "欠定"})
    repeated = []
    for pair in (("子", "午"), ("寅", "申")):
        left = [n["id"] for n in nodes if n["支"] == pair[0]]
        right = [n["id"] for n in nodes if n["支"] == pair[1]]
        if len(left) == 2 and len(right) == 1:
            repeated.append({"两同支": left, "一对支": right, "冲对": "".join(pair),
                             "依据": "YH-P-079", "原文例外线索": "二同支不冲一对支",
                             "竞争": "子午另有二子冲午例（YH-P-095）；不删除结构冲对" if pair[0] == "子"
                             else "具体有效条件待辨，不删除结构冲对"})
    # R10e: physical branch occurrences, separate from the two exact
    # repeated-clash lines in P079. Never extend that exception by symmetry.
    repeated_structure = []
    for pair in LIUCHONG:
        for x, y in (pair, pair[::-1]):
            left = [n["id"] for n in nodes if n["支"] == x]
            right = [n["id"] for n in nodes if n["支"] == y]
            if len(left) < 2 or not right:
                continue
            exact = len(left) == 2 and len(right) == 1 and (x, y) in (("子", "午"), ("寅", "申"))
            repeated_structure.append({
                "重支": x, "对支": y, "重支载体": left, "对支载体": right,
                "结构冲对数": len(left) * len(right),
                "底本例外适用范围": "P079字面线索（非有效裁决）" if exact else "无对应字面例外",
                "阶段": "原局" if all(i < len(chart["pillars"]) for i in left+right) else "含外加支",
                "实际冲效力": "欠定"})
    combinations = []
    for i, a in enumerate(nodes):
        for b in nodes[i+1:]:
            if any({a["支"], b["支"]} == set(pair) for pair in LIUHE):
                combinations.append({"两载体": [a["id"], b["id"]],
                                     "合": a["支"]+b["支"], "实际合效力": "欠定"})
    overlap = []
    for c in clashes:
        for h in combinations:
            shared = sorted(set(c["两载体"]) & set(h["两载体"]))
            if shared:
                overlap.append({"共享载体": shared, "冲对": c["两载体"], "合对": h["两载体"],
                                "优先级": "欠定"})
    month_clashes = [c for c in clashes if 1 in c["两载体"]]
    groups = []
    for g in detect_sanhe(chart, extra_zhi) + detect_sanhui(chart, extra_zhi):
        ids = [n["id"] for n in nodes if n["支"] in g["支"]]
        hits = [c for c in clashes if any(i in ids for i in c["两载体"])]
        groups.append({"局": g["局"], "成员载体": ids, "五行": g["五行"],
                       "全字齐": True, "冲对": hits, "旧无冲口径": g["成局"],
                       "实际成局": "欠定", "实际破局": "欠定"})
    return {"载体": nodes, "结构冲对": clashes, "重复冲例外": repeated,
            "重支冲结构": repeated_structure, "结构六合对": combinations,
            "冲合共享载体": overlap,
            "月支冲审查": {"结构冲对": month_clashes, "出生月令不变": True, "提纲取用受损": "欠定"},
            "会局竞争": groups,
            "依据": ["YH-P-085", "YH-P-016", "YH-P-079", "YH-P-095"],
            "限制": "结构冲对、旧无冲口径与实际冲破分开；不覆盖旧兼容字段，不以重复数决定效力"}


def heju_profile(chart, extra_zhi=None):
    """汇总会局/合/冲/刑/害，并据日主给出「会财/会官杀/会比」判据（供从格/变局使用）。"""
    dm = chart["day_master"]["stem"]
    dm_elem = relations.ELEM_OF_GAN[dm]
    sanhe = detect_sanhe(chart, extra_zhi)
    sanhui = detect_sanhui(chart, extra_zhi)
    hui = []
    for s in sanhe + sanhui:
        e = s["五行"]
        item = {"局": s["局"], "五行": e, "成局": s["成局"], "受破": s["受破"],
                **{k: s[k] for k in ("全字齐", "旧无冲口径", "结构受冲支", "实际成局", "实际破局", "实际化气")}}
        if relations.KE[dm_elem] == e:      # 我克者为财
            item["关系"] = "会财"
        elif relations.KE[e] == dm_elem:    # 克我者为官杀
            item["关系"] = "会官杀"
        elif e == dm_elem:
            item["关系"] = "会比（我党）"
        elif relations.SHENG[e] == dm_elem:
            item["关系"] = "会印"
        else:
            item["关系"] = "会食伤"
        hui.append(item)

    def _any(rel, chengju_only=False):
        return any(x["关系"] == rel and (x["成局"] or not chengju_only) for x in hui)

    return {
        "三合": sanhe,
        "三会": sanhui,
        "半合待考": detect_sanhe_pending(chart, extra_zhi),
        "六合": detect_liuhe(chart, extra_zhi),
        "六冲": detect_liuchong(chart, extra_zhi),
        "三刑": detect_xing(chart, extra_zhi),
        "六害": detect_hai(chart, extra_zhi),
        "会局关系": hui,
        "冲合权限": inspect_clash_scope(chart, extra_zhi),
        "会财": _any("会财"),                 # 存在会财局（不论成局）
        "会财_成局": _any("会财", True),       # 会财局成局（未受破）
        "会官杀": _any("会官杀"),
        "会官杀_成局": _any("会官杀", True),
        "note": "成局/受破为旧无冲结构口径；三字齐不等于实际成局，见冲不等于实际破局；半合/拱合待考；六合化气为推导。",
    }
