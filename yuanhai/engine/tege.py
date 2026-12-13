# -*- coding: utf-8 -*-
"""命名格局探测（YH-A-031）：喜忌篇诸格 + 卷五内十八格之成立/破格/欠定。

依据原文：
- YH-P-047《喜忌篇》逐格原文：
    合禄「庚申时逢戊日，名食神干旺之方；岁月犯甲丙卯寅，此乃遇而不遇」；
    印綬「月生日干无天财，乃印綬之名」；
    归禄「日禄居时没官星，号青云得路」；
    壬骑龙背「阳水叠逢辰位」；六乙鼠贵「阴木独遇子时」；
    井栏叉「庚日全逢润下（申子辰全），忌壬癸巳午之方；时遇子申其福减半」；
    刑合「六癸日时逢寅位，岁月怕戊己二方」；
    子遥巳「甲子日再逢子时，畏庚辛申酉丑午」；
    丑遥巳「辛癸日多逢丑地，不喜官星；岁时逢子巳二宫，虚名虚利」；
    拱禄拱贵「填实则凶」；时上偏财「别宫忌见」；六阴朝阳「六辛日逢戊子，嫌午未位」。
- YH-P-091 内十八格：
    正官格「月内有官星；时上兼有财星者真贵人；怕冲忌伤官七杀；喜印绶身旺财星」；
    杂气财官格「辰戌丑未月生；杀旺官少则要制伏」；
    月上偏官格「月上偏官用地支只要一位，喜身旺怕冲，喜见阳刃」；
    时上一位贵格「时上七杀一位，日主要刚强」；
    飞天禄马格「庚壬日用子字多冲午中丁己为官星，要四柱有寅并（巳/未），忌填实」。

纪律：
  · 只把原文字面能判者判「成立/破格」；原文未给足条件者标「欠定」并给并列读法（如拱禄拱贵之具体日时、
    飞天禄马之『寅并(巳/未)』文字有讹、六阴朝阳戊子/丙官两说）。
  · 格局非唯一：一名可多格读法（命例并列候选），不落最终吉凶。
  · 本模块只做「结构识别＋成破条件」，吉凶取向仍归 tuiyan 病药/去留与岁运层。
"""
from . import shishen, canggan, heju, relations, shensha

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
LU = shensha.LU  # 十干禄位


def _visible_stems(chart):
    """非日主的透干 [(position, stem, ten_god)]。"""
    dm = chart["day_master"]["stem"]
    out = []
    for p in chart["pillars"]:
        if p.get("stem_is_day_master"):
            continue
        out.append((p["position"], p["stem"], shishen.ten_god(dm, p["stem"])["name"]))
    return out


def _branches(chart):
    return [p["branch"] for p in chart["pillars"]]


def _pos_branch(chart):
    return {p["position"]: p["branch"] for p in chart["pillars"]}


def _all_tg_names(chart):
    """全部十神（透干＋藏干）名集合。"""
    from . import shishen_profile
    prof = shishen_profile.build_profile(chart)
    names = set(prof["counts"].keys())
    return names


def _cnt(branches, b):
    return branches.count(b)


def _entry(name, klass, ok, passed, broken, pending, evidence, quote, note=""):
    return {
        "格": name, "类别": klass,
        "成立": bool(ok), "满足": passed, "破格": broken, "欠定": pending,
        "evidence": evidence, "quote": quote, "note": note,
    }


def detect(chart):
    dm = chart["day_master"]["stem"]
    dm_e = relations.ELEM_OF_GAN[dm]
    pillars = chart["pillars"]
    year, month, day, hour = pillars
    stems = [p["stem"] for p in pillars]
    branches = _branches(chart)
    pb = _pos_branch(chart)
    day_gz = stems[2] + branches[2]
    hour_gz = stems[3] + branches[3]
    vis = _visible_stems(chart)
    tg_all = _all_tg_names(chart)
    has_guan = ("正官" in tg_all) or ("偏官" in tg_all)
    has_zheng = "正官" in tg_all
    has_sha = "偏官" in tg_all
    has_cai = ("正财" in tg_all) or ("偏财" in tg_all)

    cands = []

    # 1) 合禄格：戊日庚申时；岁月犯甲丙卯寅则遇而不遇
    if dm == "戊" and hour_gz == "庚申":
        broken = []
        for pos in ("年", "月"):
            if pb.get(pos) in ("卯", "寅"):
                broken.append("{}支{}（犯卯寅）".format(pos, pb[pos]))
        for pos, s, _ in vis:
            if pos in ("年", "月") and s in ("甲", "丙"):
                broken.append("{}干{}（犯甲丙）".format(pos, s))
        cands.append(_entry("合禄格", "喜忌篇", not broken, ["戊日庚申时"], broken, [],
                            "YH-P-047", "庚申时逢戊日，名食神干旺之方；岁月犯甲丙卯寅，此乃遇而不遇。"))

    # 2) 印綬格：月生日干无天财
    m_e = relations.ELEM_OF_ZHI[month["branch"]]
    if relations.SHENG[m_e] == dm_e:  # 月令生我=印
        cai_stems = [s for _, s, tg in vis if tg in ("正财", "偏财")]
        pending = [] if not cai_stems else []
        broken = ["透财{}（有财非印綬纯）".format("、".join(cai_stems))] if cai_stems else []
        cands.append(_entry("印綬格", "喜忌篇", not broken, ["月令{}生日干".format(month["branch"])],
                            broken, ["天财是否含支藏之财：原文『无天财』未明指透干或藏支"],
                            "YH-P-047", "月生日干无天财，乃印綬之名。"))

    # 3) 归禄格：日禄居时，没官星；怕冲破
    lu = LU.get(dm)
    if lu and lu == hour["branch"]:
        broken = []
        if has_guan:
            broken.append("见官杀（归禄须没官星）")
        for a, b in heju.LIUCHONG:
            if ({a, b} <= set(branches)) and (lu in (a, b)):
                broken.append("禄支{}被冲（{}）".format(lu, a + b))
        cands.append(_entry("归禄格", "喜忌篇/内十八格", not broken,
                            ["日禄在时（{}禄{}）".format(dm, lu)], broken, [],
                            "YH-P-047", "日禄居时没官星，号青云得路。"))

    # 4) 壬骑龙背：阳水叠逢辰位（辰≥2）
    if dm == "壬" and _cnt(branches, "辰") >= 2:
        cands.append(_entry("壬骑龙背格", "喜忌篇", True,
                            ["壬日辰{}见（叠逢）".format(_cnt(branches, "辰"))], [], [],
                            "YH-P-047", "阳水叠逢辰位，是壬骑龙背之乡。"))

    # 5) 六乙鼠贵：阴木独遇子时
    if dm == "乙" and hour["branch"] == "子":
        cands.append(_entry("六乙鼠贵格", "喜忌篇", True, ["乙日子时"], [],
                            ["『独』义：子仅时支一位或可多子，原文未明"],
                            "YH-P-047", "阴木独遇子时，为六乙鼠贵之地。"))

    # 6) 井栏叉格：庚日申子辰全（润下）；忌壬癸巳午；时支子申福减半
    if dm == "庚":
        hj = heju.heju_profile(chart)
        has_shenzi_chen = any("申子辰" in s["局"] for s in hj["三合"])
        if has_shenzi_chen:
            broken = []
            if any(s in ("壬", "癸") for s in stems):
                broken.append("见壬癸（忌壬癸之方）")
            if ("巳" in branches) or ("午" in branches):
                broken.append("见巳午（忌巳午之方）")
            pending = []
            if hour["branch"] in ("子", "申"):
                pending.append("时遇子申，原文『其福减半』（减福不绝）")
            cands.append(_entry("井栏叉格", "喜忌篇", not broken, ["庚日申子辰全（润下）"],
                                broken, pending, "YH-P-047",
                                "庚日全逢润下，忌壬癸巳午之方；时遇子申，其福减半。"))

    # 7) 刑合格：六癸日时逢寅位；岁月怕戊己
    if dm == "癸" and hour["branch"] == "寅":
        broken = []
        for pos, s, _ in vis:
            if pos in ("年", "月") and s in ("戊", "己"):
                broken.append("{}干{}（犯戊己）".format(pos, s))
        cands.append(_entry("刑合格", "喜忌篇", not broken, ["癸日寅时"], broken, [],
                            "YH-P-047", "六癸日时逢寅位，岁月怕戊己二方。"))

    # 8) 子遥巳格：甲子日再逢子时；畏庚辛申酉丑午
    if day_gz == "甲子" and _cnt(branches, "子") >= 2:
        broken = []
        for s in stems:
            if s in ("庚", "辛"):
                broken.append("见{}（畏庚辛）".format(s))
        for b in branches:
            if b in ("申", "酉", "丑", "午"):
                broken.append("见{}（畏申酉丑午）".format(b))
        cands.append(_entry("子遥巳格", "喜忌篇", not broken, ["甲子日、子{}见（再逢子）".format(_cnt(branches, "子"))],
                            broken, [], "YH-P-047", "甲子日再逢子时，畏庚辛申酉丑午。"))

    # 9) 丑遥巳格：辛癸日多逢丑地；不喜官星；岁时子巳虚名虚利
    if dm in ("辛", "癸") and _cnt(branches, "丑") >= 2:
        broken = []
        pending = []
        if has_guan:
            broken.append("见官星（不喜官星）")
        if pb.get("年") in ("子", "巳") or pb.get("时") in ("子", "巳"):
            pending.append("岁时见子巳（原文：虚名虚利）")
        cands.append(_entry("丑遥巳格", "喜忌篇", not broken, ["{}日丑{}见（多逢丑）".format(dm, _cnt(branches, "丑"))],
                            broken, pending, "YH-P-047", "辛癸日多逢丑地，不喜官星；岁时逢子巳二宫，虚名虚利。"))

    # 10) 拱禄拱贵：填实则凶（具体日时对原文未列 -> 欠定，仅记忌讳）
    #     检测：若四柱存在 三合/三会 中间一字被两侧夹拱之势，且拱字逢填实（拱字现于他柱）
    #     因原文未给具体拱禄/拱贵日时配对，整体标欠定，不判成立。

    # 11) 时上偏财格：时上一位偏财，别宫忌见
    if shishen.ten_god(dm, hour["stem"])["name"] == "偏财":
        others = []
        for pos, s, tg in vis:
            if pos != "时" and tg in ("正财", "偏财"):
                others.append("{}干{}".format(pos, s))
        broken = ["别宫见财{}（忌见）".format("、".join(others))] if others else []
        cands.append(_entry("时上偏财格", "喜忌篇", not broken, ["时干{}为偏财".format(hour["stem"])],
                            broken, [], "YH-P-047", "时上偏财，别宫忌见。"))

    # 12) 六阴朝阳格：六辛日逢戊子（时支子）；嫌午未；忌丙丁午冲
    if dm == "辛" and hour["branch"] == "子":
        broken = []
        pending = ["戊子/丙官两说、『子字要一位多则不中』（内十八格）与喜忌篇略有出入"]
        if "午" in branches or "未" in branches:
            broken.append("见午未（嫌午未位）")
        if any(s in ("丙", "丁") for s in stems):
            broken.append("见丙丁（忌丙丁冲官）")
        cands.append(_entry("六阴朝阳格", "喜忌篇/内十八格", not broken, ["辛日子时"], broken, pending,
                            "YH-P-047", "六辛日逢戊子，嫌午未位，运喜西方。"))

    # 13) 正官格：月内有官星（月令本气/藏干透出为正官）；怕冲、忌伤官七杀；喜印身旺财
    month_tg = {shishen.ten_god(dm, h["stem"])["name"] for h in month["hidden"]}
    if "正官" in month_tg:
        broken = []
        if "伤官" in tg_all:
            broken.append("见伤官（忌伤官破格）")
        if has_sha:
            broken.append("见七杀（忌杀混杂）")
        # 月支被冲
        for a, b in heju.LIUCHONG:
            if ({a, b} <= set(branches)) and (month["branch"] in (a, b)):
                broken.append("月支{}被冲（{}）".format(month["branch"], a + b))
        passing = ["月令藏正官"] + (["喜印"] if "正印" in tg_all or "偏印" in tg_all else [])
        cands.append(_entry("正官格", "内十八格", not broken, passing, broken, [],
                            "YH-P-091", "正官格：月内有官星是也；怕冲，忌见伤官七杀；喜印绶、身旺、财星。"))

    # 14) 杂气财官格：辰戌丑未月生，且见财或官
    if month["branch"] in ("辰", "戌", "丑", "未") and (has_cai or has_guan):
        pending = []
        passed = ["{}月生".format(month["branch"])]
        if has_cai:
            passed.append("见财")
        if has_guan:
            passed.append("见官杀")
        cands.append(_entry("杂气财官格", "内十八格", True, passed, [],
                            ["杀旺官少须制伏、多则损少则益（须岁运/制化再判）"],
                            "YH-P-091", "杂气财官格：辰戌丑未月生；杀旺官少则要制伏。"))

    # 15) 月上偏官格：月令为偏官（本气/透出七杀）且地支七杀一位；喜身旺、怕冲、喜阳刃
    if "偏官" in month_tg:
        from . import shishen_profile
        prof = shishen_profile.build_profile(chart)
        sha_cnt = prof["counts"].get("偏官", {}).get("total", 0)
        passed = ["月令藏七杀"]
        broken = []
        pending = []
        if sha_cnt > 1:
            pending.append("地支七杀{}见（原文『只要一位』，多则另论）".format(sha_cnt))
        for a, b in heju.LIUCHONG:
            if ({a, b} <= set(branches)) and (month["branch"] in (a, b)):
                broken.append("月支被冲（怕冲）")
        if chart.get("yang_ren", {}).get("hits"):
            passed.append("见阳刃（喜）")
        cands.append(_entry("月上偏官格", "内十八格", not broken, passed, broken, pending,
                            "YH-P-091", "月上偏官用地支只要一位，喜身旺、怕冲、喜见阳刃。"))

    # 16) 时上一位贵格：时上七杀一位，日主要刚强
    if shishen.ten_god(dm, hour["stem"])["name"] == "偏官":
        from . import shishen_profile
        prof = shishen_profile.build_profile(chart)
        sha_cnt = prof["counts"].get("偏官", {}).get("total", 0)
        pending = []
        if sha_cnt > 1:
            pending.append("七杀共{}见（原文要『一位』）".format(sha_cnt))
        cands.append(_entry("时上一位贵格", "内十八格", sha_cnt == 1, ["时干{}为七杀".format(hour["stem"])],
                            [], pending, "YH-P-091", "时上一位贵，藏在支中是；日主要刚强，名利方有气。"))

    # 17) 飞天禄马格：庚/壬日子多（冲午中丁己官）；忌填实（午见）；要四柱有寅并/巳未（原文有讹）
    if dm in ("庚", "壬") and _cnt(branches, "子") >= 2:
        broken = []
        pending = ["『要四柱有寅并未』文字疑讹（寅并？寅巳？寅未？），并列欠定"]
        if "午" in branches:
            broken.append("见午（填实，忌）")
        cands.append(_entry("飞天禄马格", "内十八格", not broken,
                            ["{}日子{}见（子多冲午）".format(dm, _cnt(branches, "子"))],
                            broken, pending, "YH-P-091", "飞天禄马：庚壬日用子字多冲午中丁己为官星，忌填实。"))

    # 去重（同时上一位贵两处证据合并）
    seen, uniq = set(), []
    for c in cands:
        key = c["格"]
        if key in seen:
            continue
        seen.add(key)
        uniq.append(c)
    return uniq


def tege_profile(chart):
    cands = detect(chart)
    passed = [c["格"] for c in cands if c["成立"]]
    broken = [c["格"] for c in cands if not c["成立"]]
    return {
        "候选": cands,
        "成立": passed,
        "破格": broken,
        "note": "据喜忌篇(YH-P-047)与内十八格(YH-P-091)原文字面识别；欠定处并列；一名可多格读法；吉凶归推演链病药/岁运。",
    }
