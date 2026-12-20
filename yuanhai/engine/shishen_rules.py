# -*- coding: utf-8 -*-
"""R29: 十神论层（伤官说 / 论食神 / 正官论 / 论七杀，YH-006..YH-009）规则层（实验）。

逐条回链固定 A 本段落，标注证据层级：
- 原文＝底本字面；
- 推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气，中余气不计）；
- 外部文献＝仅用于争议句的操作化说明（三命通会），不冒充《渊海子平》原文。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations, shishen
from yuanhai.engine import experimental_r14 as r14, experimental_r15 as r15
from yuanhai.engine import xiji_rules as xj
from yuanhai.tools import r13f_audit as f13f

YANG_STEMS = "甲丙戊庚壬"
CHANGSHENG = {
    "木": {"亥": "长生", "子": "沐浴", "丑": "冠带", "寅": "临官", "卯": "帝旺", "辰": "衰",
           "巳": "病", "午": "死", "未": "墓", "申": "绝", "酉": "胎", "戌": "养"},
    "火": {"寅": "长生", "卯": "沐浴", "辰": "冠带", "巳": "临官", "午": "帝旺", "未": "衰",
           "申": "病", "酉": "死", "戌": "墓", "亥": "绝", "子": "胎", "丑": "养"},
    "土": {"寅": "长生", "卯": "沐浴", "辰": "冠带", "巳": "临官", "午": "帝旺", "未": "衰",
           "申": "病", "酉": "死", "戌": "墓", "亥": "绝", "子": "胎", "丑": "养"},
    "金": {"巳": "长生", "午": "沐浴", "未": "冠带", "申": "临官", "酉": "帝旺", "戌": "衰",
           "亥": "病", "子": "死", "丑": "墓", "寅": "绝", "卯": "胎", "辰": "养"},
    "水": {"申": "长生", "酉": "沐浴", "戌": "冠带", "亥": "临官", "子": "帝旺", "丑": "衰",
           "寅": "病", "卯": "死", "辰": "墓", "巳": "绝", "午": "胎", "未": "养"},
}
SEVEN_DAY_SHA = ("甲申", "乙酉", "丁丑", "戊寅", "己卯", "辛未", "癸未")

RULES = {
    "R-SS-10": {"paragraph_id": "YH-006-P001", "name": "伤官伤尽喜见官星",
                "quote": "伤官若伤尽，却喜见官星。", "level": "原文（条件操作化为推导）"},
    "R-SS-11": {"paragraph_id": "YH-006-P005", "name": "伤官用财忌印乡",
                "quote": "伤官用财，不宜印乡。", "level": "原文（条件操作化为推导）"},
    "R-SS-12": {"paragraph_id": "YH-006-P006", "name": "伤官见官印运不妨",
                "quote": "伤官见官，印运不妨。", "level": "原文（条件操作化为推导）"},
    "R-SS-13": {"paragraph_id": "YH-006-P010", "name": "印綬比肩不忌财乡",
                "quote": "印綬比肩，不忌财乡。", "level": "原文（条件操作化为推导）"},
    "R-SS-14": {"paragraph_id": "YH-006-P011", "name": "印綬多根身旺必贫",
                "quote": "印綬多根，身旺必贫。", "level": "原文（条件操作化为推导）"},
    "R-SS-15": {"paragraph_id": "YH-006-P015", "name": "干与支同剋妻",
                "quote": "干与支同剋妻。", "level": "原文（条件操作化为推导）"},
    "R-SS-16": {"paragraph_id": "YH-006-P016", "name": "辛卯戊寅不怕杀多",
                "quote": "辛卯、戊寅不怕杀多。", "level": "原文（条件操作化为推导）"},
    "R-SS-17": {"paragraph_id": "YH-007-P005", "name": "食神喜身旺不喜印",
                "quote": "却喜身旺，不喜印綬，亦恐伤其食神也。", "level": "原文（条件操作化为推导）"},
    "R-SS-18": {"paragraph_id": "YH-009-P066", "name": "倒食（枭神夺食）",
                "quote": "凡命中带此二者，主福浅寿薄。", "level": "原文（条件操作化为推导）"},
    "R-SS-19": {"paragraph_id": "YH-007-P033", "name": "财格喜印",
                "quote": "大抵财不论偏正，皆喜印綬，必能发福。", "level": "原文（条件操作化为推导）"},
    "R-SS-20": {"paragraph_id": "YH-007-P040", "name": "偏财怕兄弟分夺",
                "quote": "只恐兄弟姊妹有夺之，则福不全", "level": "原文（条件操作化为推导）"},
    "R-SS-21": {"paragraph_id": "YH-007-P042", "name": "背禄逐马",
                "quote": "背禄逐马，守穷途而悽惶也。",
                "level": "原文（引句）+ 外部文献（三命通会·卷六·背禄逐马）定义操作化"},
    "R-SS-22": {"paragraph_id": "YH-008-P015", "name": "正官格喜印身旺忌伤官",
                "quote": "大率官星须得印綬、身旺则发；若无伤官破印，身不弱者便为贵命。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-23": {"paragraph_id": "YH-008-P030", "name": "一杀制伏二三反不作福",
                "quote": "如有一杀，而制伏有二三，复行制伏之运，反不作福。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-24": {"paragraph_id": "YH-008-P036", "name": "身旺杀浅假杀为权",
                "quote": "如身强杀浅，则是假杀为权刃。", "level": "原文（条件操作化为推导）"},
    "R-SS-25": {"paragraph_id": "YH-008-P033", "name": "七杀岁运喜忌",
                "quote": "元有制伏，可行杀旺之方；元无制伏，可行制伏之运。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-26": {"paragraph_id": "YH-009-P001", "name": "七杀忌财生",
                "quote": "忌身弱、忌见财，生忌无制", "level": "原文（条件操作化为推导）"},
    "R-SS-27": {"paragraph_id": "YH-009-P040", "name": "官印两全",
                "quote": "如带印綬，须带官星，谓之官印两全，必为贵命。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-28": {"paragraph_id": "YH-009-P032", "name": "印綬死绝之运",
                "quote": "最怕行印綬死绝之运", "level": "原文（条件操作化为推导）"},
    "R-SS-29": {"paragraph_id": "YH-009-P010", "name": "七日主杀性情",
                "quote": "甲申、乙酉、丁丑、戊寅、己卯、辛未、癸未，此七日生主杀，性急伶俐、心巧聪明。",
                "level": "原文（日柱清单，非吉凶）"},
    "R-SS-30": {"paragraph_id": "YH-009-P079", "name": "劫财多剋妻 / 伤官多剋夫",
                "quote": "男命见劫财多剋妻，女命见伤官多剋夫。此极论也。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-31": {"paragraph_id": "YH-009-P073", "name": "阳干败财 / 阴干劫财",
                "quote": "五阳见五阴为败财，主剋妻害子。", "level": "原文（条件操作化为推导）"},
}

_G17_CACHE = {}


def _benqi(b):
    return xj._benqi(b)


def _god(dm, s):
    return xj._god(dm, s)


def _stems(chart):
    return [p["stem"] for p in chart["pillars"]]


def _branches(chart):
    return [p["branch"] for p in chart["pillars"]]


def _pillars(chart):
    return chart["pillars"]


def _carriers(chart, dm, names):
    return xj._carrier_pillars(chart, dm, names)


def _bijie_pillars(chart, dm):
    out = []
    for p in chart["pillars"]:
        hit = False
        if p["position"] != "日" and _god(dm, p["stem"]) in ("比肩", "劫财"):
            hit = True
        if _god(dm, _benqi(p["branch"])) in ("比肩", "劫财"):
            hit = True
        if hit:
            out.append(p)
    return out


def _month_god(chart, dm):
    return _god(dm, _benqi(chart["pillars"][1]["branch"]))


def _elems(dm):
    me = relations.ELEM_OF_GAN[dm]
    guan = [k for k, v in relations.KE.items() if v == me][0]
    yin = [k for k, v in relations.SHENG.items() if v == me][0]
    return me, guan, yin, relations.KE[me], relations.SHENG[me]


def _g17(chart):
    key = tuple(p["stem"] + p["branch"] for p in chart["pillars"])
    if key in _G17_CACHE:
        return _G17_CACHE[key]
    try:
        c, g, pr, w = f13f.predict(list(key))
        vals = []
        for m in ("H11", "H13"):
            match = r14.strength(c, g, w[m])
            sc = r15.strength_clash(c, g, w[m], match)
            vals.append(sc["模型"]["G17"])
        val = vals[0] if vals[0] == vals[1] else "欠定"
    except Exception:
        val = "欠定"
    _G17_CACHE[key] = val
    return val


def _control_count(chart, dm):
    """制伏要素数：天干（非日干）或地支本气为食神/伤官的个数。"""
    n, items = 0, []
    for p in chart["pillars"]:
        if p["position"] != "日" and _god(dm, p["stem"]) in ("食神", "伤官"):
            n += 1
            items.append("{}干{}".format(p["position"], p["stem"]))
        if _god(dm, _benqi(p["branch"])) in ("食神", "伤官"):
            n += 1
            items.append("{}支本气{}".format(p["position"], _benqi(p["branch"])))
    return n, items


def _luck_hits(dm, gz, names):
    """岁运干支命中十神 names 的说明列表（干 + 支本气）。"""
    if not gz:
        return []
    out = []
    if _god(dm, gz[0]) in names:
        out.append("运干{}({})".format(gz[0], _god(dm, gz[0])))
    if _god(dm, _benqi(gz[1])) in names:
        out.append("运支{}本气{}({})".format(gz[1], _benqi(gz[1]), _god(dm, _benqi(gz[1]))))
    return out


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def rule_shangguan_shangjin(chart, dayun=None, year=None):
    """R-SS-10 伤官伤尽喜见官星：月令伤官格、原局无正官载体为伤尽；岁运见正官为喜。"""
    dm = chart["day_master"]["stem"]
    if _month_god(chart, dm) != "伤官":
        return _res("R-SS-10", "not_applicable", "—",
                    "月支本气非伤官（{}），不构成伤官格。".format(_month_god(chart, dm)), [])
    guan = _carriers(chart, dm, ("正官",))
    checks = ["月支本气=伤官", "正官载体柱数={}".format(len(guan))]
    if guan:
        return _res("R-SS-10", "not_triggered", "—",
                    "伤官格而原局见正官（非伤尽），按伤官见官论。", checks)
    hits = _luck_hits(dm, dayun, ("正官",)) + _luck_hits(dm, year, ("正官",))
    checks.append("岁运正官=" + ("、".join(hits) or "无"))
    if hits:
        return _res("R-SS-10", "triggered", "吉候选",
                    "伤官伤尽（原局无官）而岁运见正官，合「伤官若伤尽，却喜见官星」。", checks)
    return _res("R-SS-10", "indeterminate", "—",
                "伤官伤尽，喜见官星；当前岁运未见正官（需岁运触发）。", checks)


def rule_shangguan_yongcai_jin_ying(chart, dayun=None):
    """R-SS-11 伤官用财不宜印乡：伤官格见财，行印运夺财。"""
    dm = chart["day_master"]["stem"]
    if _month_god(chart, dm) != "伤官":
        return _res("R-SS-11", "not_applicable", "—", "月支本气非伤官。", [])
    cai = _carriers(chart, dm, ("正财", "偏财"))
    checks = ["月支本气=伤官", "财载体柱数={}".format(len(cai))]
    if not cai:
        return _res("R-SS-11", "not_applicable", "—", "伤官格而原局无财载体，非「伤官用财」。", checks)
    if not dayun:
        return _res("R-SS-11", "indeterminate", "—", "伤官用财格；需给定大运以判「印乡」。", checks)
    hits = _luck_hits(dm, dayun, ("正印", "偏印"))
    checks.append("大运印=" + ("、".join(hits) or "无"))
    if hits:
        return _res("R-SS-11", "triggered", "凶候选",
                    "伤官用财而大运见印（{}），合「伤官用财，不宜印乡」；"
                    "外部《三命通会·论伤官》另有「用财者不论印亦主亨通」之说，存异不并断。".format("、".join(hits)), checks)
    return _res("R-SS-11", "not_triggered", "—", "伤官用财，大运{}非印乡。".format(dayun), checks)


def rule_shangguan_jianguan_yin_luck(chart, dayun=None):
    """R-SS-12 伤官见官印运不妨：伤官格见正官，行印运有救。"""
    dm = chart["day_master"]["stem"]
    if _month_god(chart, dm) != "伤官":
        return _res("R-SS-12", "not_applicable", "—", "月支本气非伤官。", [])
    guan = _carriers(chart, dm, ("正官",))
    checks = ["月支本气=伤官", "正官载体柱数={}".format(len(guan))]
    if not guan:
        return _res("R-SS-12", "not_applicable", "—", "伤官格而原局无正官载体。", checks)
    if not dayun:
        return _res("R-SS-12", "indeterminate", "—", "伤官见官；需给定大运以判「印运不妨」。", checks)
    hits = _luck_hits(dm, dayun, ("正印", "偏印"))
    checks.append("大运印=" + ("、".join(hits) or "无"))
    if hits:
        return _res("R-SS-12", "triggered", "有救（中性）",
                    "伤官见官而大运见印（{}），合「伤官见官，印运不妨」。".format("、".join(hits)), checks)
    return _res("R-SS-12", "not_triggered", "—", "伤官见官，大运{}非印运。".format(dayun), checks)


def rule_yin_bijian_buji_cai(chart, dayun=None):
    """R-SS-13 印綬比肩不忌财乡：印载体与比肩透干并存，财运不忌（与 R19 印格财运凶存张力）。"""
    dm = chart["day_master"]["stem"]
    yin = _carriers(chart, dm, ("正印", "偏印"))
    bijian = any(p["position"] != "日" and _god(dm, p["stem"]) == "比肩" for p in chart["pillars"])
    checks = ["印载体柱数={}".format(len(yin)), "比肩透干=" + str(bijian)]
    if not yin or not bijian:
        return _res("R-SS-13", "not_applicable", "—", "需印载体与比肩透干并见。", checks)
    if not dayun:
        return _res("R-SS-13", "indeterminate", "—", "印比并见；需给定大运以判「财乡」。", checks)
    hits = _luck_hits(dm, dayun, ("正财", "偏财"))
    checks.append("大运财=" + ("、".join(hits) or "无"))
    if hits:
        return _res("R-SS-13", "triggered", "不忌（中性）",
                    "印綬与比肩并见而大运见财（{}），合「印綬比肩，不忌财乡」；"
                    "此条为原典单证，与 R19「印格财运破印凶」口径不同，呈现时并列不合并。".format("、".join(hits)), checks)
    return _res("R-SS-13", "not_triggered", "—", "印比并见，大运{}非财乡。".format(dayun), checks)


def rule_yin_duogen_shenwang_pin(chart):
    """R-SS-14 印綬多根身旺必贫：印载体柱>=3 且 G17 旺。"""
    dm = chart["day_master"]["stem"]
    yin = _carriers(chart, dm, ("正印", "偏印"))
    g17 = _g17(chart)
    checks = ["印载体柱数={}".format(len(yin)), "G17 旺衰=" + g17]
    if len(yin) < 3:
        return _res("R-SS-14", "not_applicable", "—", "印载体不足三柱，非「多根」。", checks)
    if g17 == "旺":
        return _res("R-SS-14", "triggered", "凶候选",
                    "印綬多根（{}柱）而身旺，合「印綬多根，身旺必贫」。".format(len(yin)), checks)
    return _res("R-SS-14", "indeterminate", "—", "印綬多根而 G17 非旺（{}），身旺条件未满足。".format(g17), checks)


def rule_ganzhi_tong_keqi(chart, gender="M"):
    """R-SS-15 干与支同剋妻：日柱干支同五行（专气日柱），男命剋妻候选。"""
    if gender != "M":
        return _res("R-SS-15", "not_applicable", "—", "原文言剋妻，女命不适用。", [])
    dm = chart["day_master"]["stem"]
    day = chart["pillars"][2]
    same = relations.ELEM_OF_GAN[day["stem"]] == relations.ELEM_OF_GAN[_benqi(day["branch"])]
    checks = ["日柱={}{}".format(day["stem"], day["branch"]), "干支同五行=" + str(same)]
    if same:
        return _res("R-SS-15", "triggered", "凶候选",
                    "日柱{}干支同五行，合「干与支同剋妻」（男命婚姻候选）。".format(day["stem"] + day["branch"]), checks)
    return _res("R-SS-15", "not_triggered", "—", "日柱{}干支不同五行。".format(day["stem"] + day["branch"]), checks)


def rule_xinmao_wuyin_bupa_sha(chart):
    """R-SS-16 辛卯、戊寅不怕杀多：日柱为辛卯或戊寅且七杀载体>=2 时作例外。"""
    dm = chart["day_master"]["stem"]
    day = chart["pillars"][2]
    gz = day["stem"] + day["branch"]
    sha = _carriers(chart, dm, ("偏官",))
    checks = ["日柱=" + gz, "七杀载体柱数={}".format(len(sha))]
    if gz not in ("辛卯", "戊寅"):
        return _res("R-SS-16", "not_applicable", "—", "日柱非辛卯/戊寅。", checks)
    if len(sha) >= 2:
        return _res("R-SS-16", "triggered", "不惧（例外）",
                    "日柱{}而七杀载体{}柱，原典特例「辛卯、戊寅不怕杀多」。".format(gz, len(sha)), checks)
    return _res("R-SS-16", "not_triggered", "—", "日柱{}而七杀不多。".format(gz), checks)


def rule_shishen_xi_shenwang_buyin(chart):
    """R-SS-17 食神喜身旺不喜印：月令食神格，见印为凶候选，身旺为吉候选。"""
    dm = chart["day_master"]["stem"]
    if _month_god(chart, dm) != "食神":
        return _res("R-SS-17", "not_applicable", "—",
                    "月支本气非食神（{}）。".format(_month_god(chart, dm)), [])
    pian = _carriers(chart, dm, ("偏印",))
    yin = _carriers(chart, dm, ("正印", "偏印"))
    g17 = _g17(chart)
    checks = ["月支本气=食神", "偏印载体柱数={}".format(len(pian)),
              "印载体柱数={}".format(len(yin)), "G17 旺衰=" + g17]
    if pian:
        return _res("R-SS-17", "triggered", "凶候选",
                    "食神格见偏印（倒食），恐伤食神，合「不喜印綬」。", checks)
    if yin:
        return _res("R-SS-17", "triggered", "凶候选",
                    "食神格见正印，印伤食神，合「不喜印綬」。", checks)
    if g17 == "旺":
        return _res("R-SS-17", "triggered", "吉候选", "食神格无印而身旺，合「却喜身旺」。", checks)
    return _res("R-SS-17", "indeterminate", "—", "食神格无印而 G17 非旺（{}）。".format(g17), checks)


def rule_daoshi_duoshi(chart):
    """R-SS-18 倒食（枭神夺食）：食神载体与偏印载体并见，主福浅寿薄。"""
    dm = chart["day_master"]["stem"]
    shi = _carriers(chart, dm, ("食神",))
    pian = _carriers(chart, dm, ("偏印",))
    checks = ["食神载体柱数={}".format(len(shi)), "偏印载体柱数={}".format(len(pian))]
    if not shi:
        return _res("R-SS-18", "not_applicable", "—", "原局无食神载体。", checks)
    if pian:
        return _res("R-SS-18", "triggered", "凶候选",
                    "食神与偏印并见，偏印剋食（倒食/吞啗煞），原文主福浅寿薄。", checks)
    return _res("R-SS-18", "not_triggered", "—", "有食神而原局无偏印载体。", checks)


def rule_caige_xiyin(chart):
    """R-SS-19 财格喜印：月令财格，身弱见印为吉候选。"""
    dm = chart["day_master"]["stem"]
    mg = _month_god(chart, dm)
    if mg not in ("正财", "偏财"):
        return _res("R-SS-19", "not_applicable", "—",
                    "月支本气非财（{}）。".format(mg), [])
    yin = _carriers(chart, dm, ("正印", "偏印"))
    g17 = _g17(chart)
    checks = ["月支本气=" + mg, "印载体柱数={}".format(len(yin)), "G17 旺衰=" + g17]
    if not yin:
        return _res("R-SS-19", "not_triggered", "—", "财格而原局无印载体。", checks)
    if g17 == "弱":
        return _res("R-SS-19", "triggered", "吉候选",
                    "财格身弱见印，合「财不论偏正，皆喜印綬，必能发福」。", checks)
    return _res("R-SS-19", "indeterminate", "—", "财格见印而 G17 非弱（{}），是否发福待辨。".format(g17), checks)


def rule_piancai_pa_xiongdi(chart):
    """R-SS-20 偏财怕兄弟分夺：偏财载体>=1 且比劫载体柱>=2。"""
    dm = chart["day_master"]["stem"]
    pian = _carriers(chart, dm, ("偏财",))
    bj = _bijie_pillars(chart, dm)
    checks = ["偏财载体柱数={}".format(len(pian)), "比劫载体柱数={}".format(len(bj))]
    if not pian:
        return _res("R-SS-20", "not_applicable", "—", "原局无偏财载体。", checks)
    if len(bj) >= 2:
        return _res("R-SS-20", "triggered", "凶候选",
                    "偏财而比劫载体{}柱，合「兄弟姊妹有夺之，则福不全」。".format(len(bj)), checks)
    return _res("R-SS-20", "not_triggered", "—", "偏财而比劫载体不足两柱。", checks)


def rule_beilu_zhuma(chart):
    """R-SS-21 背禄逐马：官杀五行在月支为绝（背禄）+ 财被比劫夺（逐马）。

    外部文献《三命通会·卷六·背禄逐马》：官为禄，甲生春夏金绝则背禄；
    财为马，被乙及亥卯未劫夺则逐马。仅作操作化说明，不并入原典引文。
    """
    dm = chart["day_master"]["stem"]
    me, guan_elem, yin_elem, cai_elem, shi_elem = _elems(dm)
    month = chart["pillars"][1]["branch"]
    guan_yun = CHANGSHENG[guan_elem][month]
    beilu = (guan_yun == "绝")
    cai = _carriers(chart, dm, ("正财", "偏财"))
    bj = _bijie_pillars(chart, dm)
    zhuma = bool(cai) and bool(bj)
    checks = ["官杀五行={}，月支{}十二运={}".format(guan_elem, month, guan_yun),
              "背禄=" + str(beilu), "财载体柱数={}".format(len(cai)),
              "比劫载体柱数={}".format(len(bj)), "逐马=" + str(zhuma)]
    if beilu and zhuma:
        return _res("R-SS-21", "triggered", "凶候选",
                    "官星绝于月令（背禄）而财被比劫分夺（逐马），合「背禄逐马，守穷途而悽惶也」。", checks)
    if beilu:
        return _res("R-SS-21", "indeterminate", "—", "见背禄而未成逐马（财未并比劫）。", checks)
    if zhuma:
        return _res("R-SS-21", "indeterminate", "—", "见逐马而未成背禄（官星未绝于月令）。", checks)
    return _res("R-SS-21", "not_triggered", "—", "背禄、逐马均未见。", checks)


def rule_zhangguan_xi_yin_shenwang(chart):
    """R-SS-22 正官格喜印身旺忌伤官：月令正官格，伤官破格为凶，印+身旺为吉。"""
    dm = chart["day_master"]["stem"]
    if _month_god(chart, dm) != "正官":
        return _res("R-SS-22", "not_applicable", "—",
                    "月支本气非正官（{}）。".format(_month_god(chart, dm)), [])
    shang = _carriers(chart, dm, ("伤官",))
    yin = _carriers(chart, dm, ("正印", "偏印"))
    g17 = _g17(chart)
    checks = ["月支本气=正官", "伤官载体柱数={}".format(len(shang)),
              "印载体柱数={}".format(len(yin)), "G17 旺衰=" + g17]
    if shang:
        return _res("R-SS-22", "triggered", "凶候选",
                    "正官格见伤官，合「若无伤官破印，身不弱者便为贵命」之反例（伤官破格）。", checks)
    if yin and g17 == "旺":
        return _res("R-SS-22", "triggered", "吉候选",
                    "正官格无伤官而印綬、身旺兼备，合「官星须得印綬、身旺则发」。", checks)
    if yin or g17 == "旺":
        return _res("R-SS-22", "indeterminate", "—", "正官格得印或身旺之一，未兼备。", checks)
    return _res("R-SS-22", "not_triggered", "—", "正官格无伤官，亦未见印与身旺。", checks)


def rule_yisha_zhifu_ersan(chart):
    """R-SS-23 一杀制伏二三反不作福：七杀载体柱==1 且制伏要素>=2。"""
    dm = chart["day_master"]["stem"]
    sha = _carriers(chart, dm, ("偏官",))
    n, items = _control_count(chart, dm)
    checks = ["七杀载体柱数={}".format(len(sha)), "制伏要素({})={}".format(n, "、".join(items) or "无")]
    if len(sha) != 1:
        return _res("R-SS-23", "not_applicable", "—", "七杀载体非一位。", checks)
    if n >= 2:
        return _res("R-SS-23", "triggered", "凶候选",
                    "一杀而制伏要素{}项，合「制伏有二三，复行制伏之运，反不作福」。".format(n), checks)
    return _res("R-SS-23", "not_triggered", "—", "一杀而制伏要素不足二三。", checks)


def rule_shenwang_shaqian_quan(chart):
    """R-SS-24 身旺杀浅假杀为权：七杀载体柱==1 且 G17 旺。"""
    dm = chart["day_master"]["stem"]
    sha = _carriers(chart, dm, ("偏官",))
    g17 = _g17(chart)
    checks = ["七杀载体柱数={}".format(len(sha)), "G17 旺衰=" + g17]
    if not sha:
        return _res("R-SS-24", "not_applicable", "—", "原局无七杀载体。", checks)
    if len(sha) >= 2:
        return _res("R-SS-24", "not_triggered", "—", "七杀载体多（{}柱），非「杀浅」。".format(len(sha)), checks)
    if g17 == "旺":
        return _res("R-SS-24", "triggered", "吉候选",
                    "七杀一位而身旺，合「身强杀浅，假杀为权」。", checks)
    return _res("R-SS-24", "indeterminate", "—", "七杀一位而 G17 非旺（{}）。".format(g17), checks)


def rule_qisha_suiyun_xiji(chart, dayun=None):
    """R-SS-25 七杀岁运喜忌：元有制伏可行杀旺之方；元无制伏可行制伏之运，行杀旺则祸。"""
    dm = chart["day_master"]["stem"]
    sha = _carriers(chart, dm, ("偏官",))
    if not sha:
        return _res("R-SS-25", "not_applicable", "—", "原局无七杀载体。", [])
    n, items = _control_count(chart, dm)
    checks = ["七杀载体柱数={}".format(len(sha)), "制伏要素({})={}".format(n, "、".join(items) or "无")]
    if not dayun:
        return _res("R-SS-25", "indeterminate", "—", "七杀格；需给定大运以判岁运喜忌。", checks)
    sha_luck = _luck_hits(dm, dayun, ("偏官", "正官"))
    ctrl_luck = _luck_hits(dm, dayun, ("食神", "伤官"))
    checks.append("大运杀旺=" + ("、".join(sha_luck) or "无"))
    checks.append("大运制伏=" + ("、".join(ctrl_luck) or "无"))
    if n >= 1:
        if sha_luck:
            return _res("R-SS-25", "triggered", "吉候选",
                        "元有制伏而大运行杀旺（{}），合「元有制伏，可行杀旺之方」。".format("、".join(sha_luck)), checks)
        return _res("R-SS-25", "not_triggered", "—", "元有制伏，大运{}非杀旺之方。".format(dayun), checks)
    if ctrl_luck:
        return _res("R-SS-25", "triggered", "吉候选",
                    "元无制伏而大运行制伏（{}），合「元无制伏，可行制伏之运」。".format("、".join(ctrl_luck)), checks)
    if sha_luck:
        return _res("R-SS-25", "triggered", "凶候选",
                    "元无制伏而大运行杀旺（{}），合「行杀旺运无制伏则祸作」。".format("、".join(sha_luck)), checks)
    return _res("R-SS-25", "not_triggered", "—", "元无制伏，大运{}非制伏亦非杀旺。".format(dayun), checks)


def rule_qisha_ji_caisheng(chart):
    """R-SS-26 七杀忌财生：七杀载体>=1 且财载体>=1。"""
    dm = chart["day_master"]["stem"]
    sha = _carriers(chart, dm, ("偏官",))
    cai = _carriers(chart, dm, ("正财", "偏财"))
    checks = ["七杀载体柱数={}".format(len(sha)), "财载体柱数={}".format(len(cai))]
    if not sha:
        return _res("R-SS-26", "not_applicable", "—", "原局无七杀载体。", checks)
    if cai:
        return _res("R-SS-26", "triggered", "凶候选",
                    "七杀与财并见，财能生杀，合「忌见财，生忌无制」。", checks)
    return _res("R-SS-26", "not_triggered", "—", "有七杀而原局无财载体。", checks)


def rule_guan_yin_liangquan(chart):
    """R-SS-27 官印两全：印载体与正官载体并见。"""
    dm = chart["day_master"]["stem"]
    yin = _carriers(chart, dm, ("正印", "偏印"))
    guan = _carriers(chart, dm, ("正官",))
    checks = ["印载体柱数={}".format(len(yin)), "正官载体柱数={}".format(len(guan))]
    if not yin:
        return _res("R-SS-27", "not_applicable", "—", "原局无印载体。", checks)
    if guan:
        return _res("R-SS-27", "triggered", "吉候选",
                    "印綬与正官并见，合「官印两全，必为贵命」。", checks)
    return _res("R-SS-27", "not_triggered", "—", "有印而无正官载体。", checks)


def rule_yin_sijue_luck(chart, dayun=None):
    """R-SS-28 印綬死绝之运：印载体>=1 且大运支为印五行死/绝位（阳干十二运）。"""
    dm = chart["day_master"]["stem"]
    yin = _carriers(chart, dm, ("正印", "偏印"))
    if not yin:
        return _res("R-SS-28", "not_applicable", "—", "原局无印载体。", [])
    me, guan_elem, yin_elem, cai_elem, shi_elem = _elems(dm)
    checks = ["印载体柱数={}".format(len(yin)), "印五行=" + yin_elem]
    if not dayun:
        return _res("R-SS-28", "indeterminate", "—", "有印；需给定大运以判「印綬死绝之运」。", checks)
    yun = CHANGSHENG[yin_elem][dayun[1]]
    checks.append("大运{}支{}，印十二运={}".format(dayun, dayun[1], yun))
    if yun in ("死", "绝"):
        return _res("R-SS-28", "triggered", "凶候选",
                    "大运{}临印綬{}地，合「最怕行印綬死绝之运」。".format(dayun, yun), checks)
    return _res("R-SS-28", "not_triggered", "—", "大运{}非印綬死绝（{}）。".format(dayun, yun), checks)


def rule_seven_day_sha(chart):
    """R-SS-29 七日主杀：日柱属七日主杀清单（原文性情描述，非吉凶）。"""
    day = chart["pillars"][2]
    gz = day["stem"] + day["branch"]
    checks = ["日柱=" + gz]
    if gz in SEVEN_DAY_SHA:
        return _res("R-SS-29", "triggered", "性情（非吉凶）",
                    "日柱{}为七日主杀之一：性急伶俐、心巧聪明（原文性情描述）。".format(gz), checks)
    return _res("R-SS-29", "not_applicable", "—", "日柱{}不在七日主杀清单。".format(gz), checks)


def rule_jiecai_duo_shangguan_duo(chart, gender="M"):
    """R-SS-30 男命劫财多剋妻 / 女命伤官多剋夫：载体柱>=2。"""
    dm = chart["day_master"]["stem"]
    if gender == "M":
        bj = _bijie_pillars(chart, dm)
        checks = ["男命", "劫财载体柱数={}".format(len(bj))]
        if len(bj) >= 2:
            return _res("R-SS-30", "triggered", "凶候选",
                        "男命劫财载体{}柱，合「男命见劫财多剋妻」。".format(len(bj)), checks)
        return _res("R-SS-30", "not_triggered", "—", "男命劫财载体不足两柱。", checks)
    shang = _carriers(chart, dm, ("伤官",))
    checks = ["女命", "伤官载体柱数={}".format(len(shang))]
    if len(shang) >= 2:
        return _res("R-SS-30", "triggered", "凶候选",
                    "女命伤官载体{}柱，合「女命见伤官多剋夫」。".format(len(shang)), checks)
    return _res("R-SS-30", "not_triggered", "—", "女命伤官载体不足两柱。", checks)


def rule_yang_jiecai_baiyang(chart):
    """R-SS-31 阳干败财 / 阴干劫财：见劫财载体，阳日干主败财，阴日干主破耗。"""
    dm = chart["day_master"]["stem"]
    bj = _bijie_pillars(chart, dm)
    yang = dm in YANG_STEMS
    checks = ["日干={}（{}）".format(dm, "阳" if yang else "阴"), "劫财载体柱数={}".format(len(bj))]
    if not bj:
        return _res("R-SS-31", "not_triggered", "—", "原局不见劫财载体。", checks)
    if yang:
        return _res("R-SS-31", "triggered", "凶候选",
                    "阳日干见劫财载体{}柱，原文「五阳见五阴为败财，主剋妻害子」。".format(len(bj)), checks)
    return _res("R-SS-31", "triggered", "凶候选",
                "阴日干见劫财载体{}柱，原文「五阴见五阳为劫财，主破耗、防小人，不剋妻」。".format(len(bj)), checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 22 条十神论规则。"""
    return [
        rule_shangguan_shangjin(chart, dayun=dayun, year=year),
        rule_shangguan_yongcai_jin_ying(chart, dayun=dayun),
        rule_shangguan_jianguan_yin_luck(chart, dayun=dayun),
        rule_yin_bijian_buji_cai(chart, dayun=dayun),
        rule_yin_duogen_shenwang_pin(chart),
        rule_ganzhi_tong_keqi(chart, gender=gender),
        rule_xinmao_wuyin_bupa_sha(chart),
        rule_shishen_xi_shenwang_buyin(chart),
        rule_daoshi_duoshi(chart),
        rule_caige_xiyin(chart),
        rule_piancai_pa_xiongdi(chart),
        rule_beilu_zhuma(chart),
        rule_zhangguan_xi_yin_shenwang(chart),
        rule_yisha_zhifu_ersan(chart),
        rule_shenwang_shaqian_quan(chart),
        rule_qisha_suiyun_xiji(chart, dayun=dayun),
        rule_qisha_ji_caisheng(chart),
        rule_guan_yin_liangquan(chart),
        rule_yin_sijue_luck(chart, dayun=dayun),
        rule_seven_day_sha(chart),
        rule_jiecai_duo_shangguan_duo(chart, gender=gender),
        rule_yang_jiecai_baiyang(chart),
    ]
