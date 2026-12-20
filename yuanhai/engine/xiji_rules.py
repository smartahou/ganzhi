# -*- coding: utf-8 -*-
"""R28: 喜忌篇（YH-023）明示断语规则层（实验）。

只处理 R26 队列中语义明确、可用结构谓词直接判定的句子；每条规则回链固定 A 本
段落，标注证据层级（原文＝底本字面；推导＝把原文条件操作化为可计算谓词）。
不改严格引擎、不改任何冻结实验层。

规则：
- R-XJ-01 YH-023-P036 无杀女人之命，一贵可作良人。
- R-XJ-02 YH-023-P021 月令虽逢建禄，切忌会杀为凶。
- R-XJ-03 YH-023-P051 官星正气，忌见刑冲。
- R-XJ-04 YH-023-P002 时逢七杀，见之未必为凶；月制干强，其杀反为权印。
- R-XJ-05 YH-023-P085 日主无依，却喜运行财地。
- R-XJ-06 YH-023-P054 七杀偏官，喜制伏，不宜太过。
- R-XJ-07 YH-023-P052 时上偏财，怕逢兄弟。
"""
from yuanhai.engine import canggan, shishen, relations

LU = {"甲": "寅", "乙": "卯", "丙": "巳", "丁": "午", "戊": "巳",
      "己": "午", "庚": "申", "辛": "酉", "壬": "亥", "癸": "子"}
SANHE = [("申子辰", "水"), ("亥卯未", "木"), ("寅午戌", "火"), ("巳酉丑", "金")]
SANHUI = [("寅卯辰", "木"), ("巳午未", "火"), ("申酉戌", "金"), ("亥子丑", "水")]
LIUCHONG = {"子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥"}
XING_TRIOS = ("寅巳申", "丑戌未")
XING_PAIRS = {frozenset(("子", "卯"))}
ZIXING = {"辰", "午", "酉", "亥"}
CONTROL_OVER_THRESHOLD = 3  # 推导阈值：制伏要素 >=3 记「太过候选」

RULES = {
    "R-XJ-01": {"paragraph_id": "YH-023-P036", "name": "女命无杀一贵",
                "quote": "无杀女人之命，一贵可作良人。",
                "level": "原文（条件操作化为推导）"},
    "R-XJ-02": {"paragraph_id": "YH-023-P021", "name": "建禄切忌会杀",
                "quote": "月令虽逢建禄，切忌会杀为凶。",
                "level": "原文（条件操作化为推导）"},
    "R-XJ-03": {"paragraph_id": "YH-023-P051", "name": "官星正气忌见刑冲",
                "quote": "官星正气，忌见刑冲。",
                "level": "原文（条件操作化为推导）"},
    "R-XJ-04": {"paragraph_id": "YH-023-P002", "name": "时逢七杀月制干强",
                "quote": "若乃，时逢七杀，见之未必为凶；月制干强，其杀反为权印。",
                "level": "原文（条件操作化为推导）"},
    "R-XJ-05": {"paragraph_id": "YH-023-P085", "name": "日主无依喜行财地",
                "quote": "日主无依，却喜运行财地。",
                "level": "原文（条件操作化为推导）"},
    "R-XJ-06": {"paragraph_id": "YH-023-P054", "name": "七杀喜制伏不宜太过",
                "quote": "七杀偏官，喜制伏，不宜太过。",
                "level": "原文（条件操作化为推导）"},
    "R-XJ-07": {"paragraph_id": "YH-023-P052", "name": "时上偏财怕逢兄弟",
                "quote": "时上偏财，怕逢兄弟。",
                "level": "原文（条件操作化为推导）"},
}


def _clash(a, b):
    return (a + b) in LIUCHONG or (b + a) in LIUCHONG


def _xing(a, b):
    if a == b:
        return a in ZIXING
    if frozenset((a, b)) in XING_PAIRS:
        return True
    return any(a in t and b in t for t in XING_TRIOS)


def _benqi(branch):
    return [h for h in canggan.hidden_of(branch) if h["qi"] == "本气"][0]["stem"]


def _god(dm, stem):
    name = shishen.ten_god(dm, stem)["name"]
    return "偏官" if name == "七杀" else name


def _stems(chart):
    return [p["stem"] for p in chart["pillars"]]


def _branches(chart):
    return [p["branch"] for p in chart["pillars"]]


def _benqi_gods(chart, dm):
    return [_god(dm, _benqi(b)) for b in _branches(chart)]


def _carrier_pillars(chart, dm, names):
    """柱级载体：天干或地支本气十神命中 names 的柱数（不重复计同柱）。"""
    out = []
    for i, p in enumerate(chart["pillars"]):
        if _god(dm, p["stem"]) in names or _god(dm, _benqi(p["branch"])) in names:
            out.append(i)
    return out


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def rule_female_one_official(chart, gender="M"):
    """R-XJ-01 女命无杀一贵。载体=柱级（天干或地支本气），中余气不计。"""
    if gender != "F":
        return _res("R-XJ-01", "not_applicable", "—", "非女命，不适用。", ["性别=" + str(gender)])
    dm = chart["day_master"]["stem"]
    sha = len(_carrier_pillars(chart, dm, ("偏官",)))
    guan = len(_carrier_pillars(chart, dm, ("正官",)))
    checks = ["七杀载体柱数={}".format(sha), "正官载体柱数={}".format(guan)]
    if sha == 0 and guan == 1:
        return _res("R-XJ-01", "triggered", "吉候选", "无七杀而正官一位，合「一贵可作良人」。", checks)
    if sha == 0 and guan == 0:
        return _res("R-XJ-01", "indeterminate", "—", "无七杀亦无正官，「一贵」无所指。", checks)
    return _res("R-XJ-01", "not_triggered", "—", "见七杀或正官不止一位，不满足「无杀、一贵」。", checks)


def rule_jianlu_hui_sha(chart):
    """R-XJ-02 建禄会杀：月支=日干禄位，四支全字三合/三会成官杀五行局。"""
    dm = chart["day_master"]["stem"]
    branches = _branches(chart)
    month = branches[1]
    if month != LU[dm]:
        return _res("R-XJ-02", "not_applicable", "—",
                    "月支{}非{}日建禄（{}）。".format(month, dm, LU[dm]), ["月支=" + month])
    guan_elem = [k for k, v in relations.KE.items() if v == relations.ELEM_OF_GAN[dm]][0]
    full, half = [], []
    for trio, elem in SANHE:
        if elem == guan_elem:
            if all(b in branches for b in trio):
                full.append("三合" + trio)
            elif len([b for b in trio if b in branches]) >= 2:
                half.append("半合" + "".join(b for b in trio if b in branches))
    for trio, elem in SANHUI:
        if elem == guan_elem and all(b in branches for b in trio):
            full.append("三会" + trio)
    checks = ["月支={}（{}禄）".format(month, dm), "官杀五行=" + guan_elem,
              "全字会杀局=" + ("、".join(full) or "无"), "半合=" + ("、".join(half) or "无")]
    if full:
        return _res("R-XJ-02", "triggered", "凶候选",
                    "月令建禄而四支全字会成官杀局（{}），合「切忌会杀为凶」。".format("、".join(full)), checks)
    if half:
        return _res("R-XJ-02", "indeterminate", "—", "仅见半合官杀，是否成「会杀」待辨。", checks)
    return _res("R-XJ-02", "not_triggered", "—", "建禄而不见会杀局。", checks)


def rule_official_clash_xing(chart):
    """R-XJ-03 官星正气忌见刑冲：正官载体（透干或本气）所在支被原局其他支冲/刑。"""
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    carriers = []
    for i, p in enumerate(pillars):
        if _god(dm, p["stem"]) == "正官":
            carriers.append((i, "透干"))
        if _god(dm, _benqi(p["branch"])) == "正官":
            carriers.append((i, "本气"))
    if not carriers:
        return _res("R-XJ-03", "not_applicable", "—", "原局无正官载体（透干/本气）。", [])
    hits, seen = [], set()
    for i, kind in carriers:
        b = pillars[i]["branch"]
        for j, p in enumerate(pillars):
            if j == i:
                continue
            other = p["branch"]
            if _clash(b, other):
                key = (i, j, "冲")
                if key not in seen:
                    seen.add(key)
                    hits.append("正官载体{}{}支{}被{}支{}冲".format(pillars[i]["position"], kind, b, p["position"], other))
            elif _xing(b, other):
                key = (i, j, "刑")
                if key not in seen:
                    seen.add(key)
                    hits.append("正官载体{}{}支{}与{}支{}刑".format(pillars[i]["position"], kind, b, p["position"], other))
    checks = ["正官载体=" + "、".join("{}{}".format(pillars[i]["position"], k) for i, k in carriers),
              "刑冲命中=" + ("；".join(hits) or "无")]
    if hits:
        return _res("R-XJ-03", "triggered", "凶候选",
                    "正官载体见刑冲：{}，合「官星正气，忌见刑冲」。".format("；".join(hits)), checks)
    return _res("R-XJ-03", "not_triggered", "—", "正官载体未见原局刑冲。", checks)


def rule_hour_sha_month_control(chart):
    """R-XJ-04 时逢七杀月制干强：时干七杀，月干/月支本气食伤为制，日主通本气根为干强。"""
    dm = chart["day_master"]["stem"]
    hour = chart["pillars"][3]
    if _god(dm, hour["stem"]) != "偏官":
        return _res("R-XJ-04", "not_applicable", "—",
                    "时干{}非七杀（{}）。".format(hour["stem"], _god(dm, hour["stem"])),
                    ["时干十神=" + _god(dm, hour["stem"])])
    month = chart["pillars"][1]
    controls = []
    if _god(dm, month["stem"]) in ("食神", "伤官"):
        controls.append("月干{}({})".format(month["stem"], _god(dm, month["stem"])))
    if _god(dm, _benqi(month["branch"])) in ("食神", "伤官"):
        controls.append("月支{}本气{}({})".format(month["branch"], _benqi(month["branch"]), _god(dm, _benqi(month["branch"]))))
    me = relations.ELEM_OF_GAN[dm]
    rooted = any(relations.ELEM_OF_GAN[_benqi(b)] == me for b in _branches(chart))
    checks = ["时干七杀", "月制=" + ("、".join(controls) or "无"), "日主通本气根=" + str(rooted)]
    if controls and rooted:
        return _res("R-XJ-04", "triggered", "吉候选",
                    "时逢七杀而月有制、日主通根，合「月制干强，其杀反为权印」。", checks)
    if not controls:
        return _res("R-XJ-04", "not_triggered", "—", "时逢七杀而月无食伤制伏，不按权印读。", checks)
    return _res("R-XJ-04", "indeterminate", "—", "月有制而日主无本气根，「干强」未满足（旺衰另辨）。", checks)


def rule_rootless_wealth_luck(chart, dayun=None):
    """R-XJ-05 日主无依喜行财地。无依=无本气根、无印载体、无比劫透干；财地=运支本气财。"""
    dm = chart["day_master"]["stem"]
    me = relations.ELEM_OF_GAN[dm]
    yin_elem = [k for k, v in relations.SHENG.items() if v == me][0]
    cai_elem = relations.KE[me]
    stems = _stems(chart)
    other_stems = stems[:2] + stems[3:]  # 排除日干本身（对自身恒为比肩）
    bqs = [_benqi(b) for b in _branches(chart)]
    rooted = any(relations.ELEM_OF_GAN[s] == me for s in bqs)
    has_yin = any(relations.ELEM_OF_GAN[s] == yin_elem for s in other_stems + bqs)
    has_bijie_stem = any(_god(dm, s) in ("比肩", "劫财") for s in other_stems)
    wuyi = (not rooted) and (not has_yin) and (not has_bijie_stem)
    checks = ["本气根=" + str(rooted), "印载体=" + str(has_yin), "比劫透干=" + str(has_bijie_stem)]
    if rooted:
        return _res("R-XJ-05", "not_applicable", "—", "日主有本气根，非「无依」。", checks)
    if not wuyi:
        return _res("R-XJ-05", "indeterminate", "—",
                    "日主无本气根但有印或比劫虚透，是否作「无依」待辨。", checks)
    if not dayun:
        return _res("R-XJ-05", "indeterminate", "—", "日主无依；需给定大运以判「运行财地」。", checks)
    be = relations.ELEM_OF_GAN[_benqi(dayun[1])]
    checks.append("大运{}支{}本气五行={}".format(dayun, dayun[1], be))
    if be == cai_elem:
        return _res("R-XJ-05", "triggered", "吉候选",
                    "日主无依而大运{}支本气为财，合「却喜运行财地」。".format(dayun), checks)
    return _res("R-XJ-05", "not_triggered", "—", "日主无依，但大运{}支本气非财。".format(dayun), checks)


def rule_sha_control(chart):
    """R-XJ-06 七杀喜制伏不宜太过。制伏要素=天干或地支本气为食神/伤官。"""
    dm = chart["day_master"]["stem"]
    pillars = chart["pillars"]
    sha = [i for i, p in enumerate(pillars)
           if _god(dm, p["stem"]) == "偏官" or _god(dm, _benqi(p["branch"])) == "偏官"]
    if not sha:
        return _res("R-XJ-06", "not_applicable", "—", "原局无七杀载体（透干/本气）。", [])
    zhi = []
    for p in pillars:
        if _god(dm, p["stem"]) in ("食神", "伤官"):
            zhi.append("{}干{}".format(p["position"], p["stem"]))
        if _god(dm, _benqi(p["branch"])) in ("食神", "伤官"):
            zhi.append("{}支本气{}".format(p["position"], _benqi(p["branch"])))
    n = len(zhi)
    checks = ["七杀载体柱=" + "、".join(pillars[i]["position"] for i in sha),
              "制伏要素({})={}".format(n, "、".join(zhi) or "无"),
              "推导阈值: 制伏要素>={} 记太过候选".format(CONTROL_OVER_THRESHOLD)]
    if n == 0:
        return _res("R-XJ-06", "indeterminate", "—", "七杀无食伤制伏要素；原文只言喜制伏，未直断凶。", checks)
    if n >= CONTROL_OVER_THRESHOLD:
        return _res("R-XJ-06", "triggered", "凶候选",
                    "七杀制伏要素{}项，达推导阈值{}，疑「制伏太过」。".format(n, CONTROL_OVER_THRESHOLD), checks)
    return _res("R-XJ-06", "triggered", "吉候选",
                "七杀有制伏要素{}项且未及推导阈值，合「喜制伏」。".format(n), checks)


def rule_hour_wealth_fear_brothers(chart):
    """R-XJ-07 时上偏财怕逢兄弟：时干偏财，其余柱见比肩/劫财载体（透干或本气）。"""
    dm = chart["day_master"]["stem"]
    hour = chart["pillars"][3]
    if _god(dm, hour["stem"]) != "偏财":
        return _res("R-XJ-07", "not_applicable", "—",
                    "时干{}非偏财（{}）。".format(hour["stem"], _god(dm, hour["stem"])),
                    ["时干十神=" + _god(dm, hour["stem"])])
    hits = []
    for p in chart["pillars"][:3]:
        if p["position"] != "日" and _god(dm, p["stem"]) in ("比肩", "劫财"):
            hits.append("{}干{}".format(p["position"], p["stem"]))
        if _god(dm, _benqi(p["branch"])) in ("比肩", "劫财"):
            hits.append("{}支本气{}".format(p["position"], _benqi(p["branch"])))
    checks = ["时干偏财", "别宫比劫载体=" + ("、".join(hits) or "无")]
    if hits:
        return _res("R-XJ-07", "triggered", "凶候选",
                    "时上偏财而别宫见比劫（{}），合「怕逢兄弟」。".format("、".join(hits)), checks)
    return _res("R-XJ-07", "not_triggered", "—", "时上偏财，别宫未见比劫载体。", checks)


def evaluate_all(chart, dayun=None, gender="M"):
    """按固定顺序评估 7 条规则，返回列表。"""
    return [
        rule_female_one_official(chart, gender=gender),
        rule_jianlu_hui_sha(chart),
        rule_official_clash_xing(chart),
        rule_hour_sha_month_control(chart),
        rule_rootless_wealth_luck(chart, dayun=dayun),
        rule_sha_control(chart),
        rule_hour_wealth_fear_brothers(chart),
    ]
