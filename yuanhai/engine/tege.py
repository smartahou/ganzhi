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
  · 只把原文字面能判者判「成立/破格」；原文未给足条件者标「欠定」并给并列读法（如拱禄拱贵的残缺日时表、
    飞天禄马之『寅并(巳/未)』文字有讹、六阴朝阳戊子/丙官两说）。
  · 格局非唯一：一名可多格读法（命例并列候选），不落最终吉凶。
  · 本模块只做「结构识别＋成破条件」，吉凶取向仍归 tuiyan 病药/去留与岁运层。
"""
from . import shishen, shishen_profile, heju, relations, shensha, zhaqi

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


def _star_locations(prof, *names, position=None):
    """忌神的出现位置须可回查。这里只说明载体，不能证明已发生作用。"""
    return "、".join(p["position"] + ("干透" if p["where"] == "stem" else "支藏")
                     + p["stem"] + ("（" + p["qi"] + "）" if p["qi"] else "")
                     for name in names for p in prof["positions"].get(name, [])
                     if position is None or p["position"] == position)


def _cnt(branches, b):
    return branches.count(b)


def _entry(name, klass, ok, passed, broken, pending, evidence, quote, note=""):
    return {
        "格": name, "类别": klass,
        "成立": bool(ok), "状态": "成立" if ok else ("破格" if broken else "欠定"),
        "满足": passed, "破格": broken, "欠定": pending,
        "结构检索状态": "旧门槛通过" if ok else ("旧门槛存在冲突" if broken else "待证"),
        "实际成格": "欠定", "实际破格": "欠定",
        "字段口径": "成立、状态及破格为旧字面检索字段，不等于实际成破",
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
    prof = shishen_profile.build_profile(chart)
    tg_all = set(prof["counts"])
    has_guan = ("正官" in tg_all) or ("偏官" in tg_all)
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
        broken = ["透财{}（有财非印綬纯）".format("、".join(cai_stems))] if cai_stems else []
        cands.append(_entry("印綬格", "喜忌篇", not broken, ["月令{}生日干".format(month["branch"])],
                            broken, ["天财是否含支藏之财：原文『无天财』未明指透干或藏支"],
                            "YH-P-047", "月生日干无天财，乃印綬之名。"))

    # 3) 归禄格：日禄居时，没官星；怕冲破
    lu = LU.get(dm)
    if lu and lu == hour["branch"]:
        broken = []
        if has_guan:
            broken.append("见官杀（含藏口径）" + _star_locations(prof, "正官", "偏官"))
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
        water = next((s for s in hj["三合"] if "申子辰" in s["局"]), None)
        if water:
            broken = []
            if not water["成局"]:
                broken.append("申子辰受破（{}，YH-P-091）".format(water["受破"]))
            if any(s in ("壬", "癸") for s in stems):
                broken.append("见壬癸（忌壬癸之方）")
            if ("巳" in branches) or ("午" in branches):
                broken.append("见巳午（忌巳午之方）")
            pending = []
            if hour["branch"] in ("子", "申"):
                pending.append("时遇子申，原文『其福减半』（减福不绝）")
            cands.append(_entry("井栏叉格", "喜忌篇", not broken, ["庚日申子辰全（润下）"],
                                broken, pending, "YH-P-047 / YH-P-091",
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
    if day_gz == "甲子" and hour["branch"] == "子":
        broken = []
        for s in stems:
            if s in ("庚", "辛"):
                broken.append("见{}（畏庚辛）".format(s))
        for b in branches:
            if b in ("申", "酉", "丑", "午"):
                broken.append("见{}（畏申酉丑午）".format(b))
        cands.append(_entry("子遥巳格", "喜忌篇", not broken, ["甲子日逢子时"],
                            broken, [], "YH-P-047", "甲子日再逢子时，畏庚辛申酉丑午。"))

    # 9) 丑遥巳格：辛癸日多逢丑地；不喜官星；岁时子巳虚名虚利
    if dm in ("辛", "癸") and _cnt(branches, "丑") >= 2:
        broken = []
        pending = []
        if has_guan:
            broken.append("见官星（含藏口径）" + _star_locations(prof, "正官", "偏官"))
        if pb.get("年") in ("子", "巳") or pb.get("时") in ("子", "巳"):
            pending.append("岁时见子巳（原文：虚名虚利）")
        cands.append(_entry("丑遥巳格", "喜忌篇", not broken, ["{}日丑{}见（多逢丑）".format(dm, _cnt(branches, "丑"))],
                            broken, pending, "YH-P-047", "辛癸日多逢丑地，不喜官星；岁时逢子巳二宫，虚名虚利。"))

    # 10) 卷五可辨的四组有方向的日时对。残缺处不补，配对仅供查考。
    gong = {("甲寅", "甲子"): ("拱贵", "丑"), ("戊申", "戊午"): ("拱贵", "未"),
            ("己未", "己巳"): ("拱禄", "午"), ("戊辰", "戊午"): ("拱禄", "巳")}
    if (day_gz, hour_gz) in gong:
        kind, target = gong[day_gz, hour_gz]
        passed = ["{}日{}时（{}线索）".format(day_gz, hour_gz, kind)]
        if target in branches[:2]:
            passed.append("年月见{}，填实线索".format(target))
        cands.append(_entry("拱禄拱贵", "内十八格", False, passed, [],
                            ["日时表有讹脱，夹支取法属推导，暂不裁成破"],
                            "YH-P-047 / YH-P-091", "拱禄拱贵，填实则凶。"))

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
    if dm == "辛" and hour_gz == "戊子":
        broken = []
        pending = []
        if _cnt(branches, "子") > 1:
            broken.append("子字多见（卷五只取一位，YH-P-091）")
        if "午" in branches or "未" in branches:
            broken.append("见午未（嫌午未位）")
        if any(s in ("丙", "丁") for s in stems):
            broken.append("见丙丁（忌丙丁冲官）")
        cands.append(_entry("六阴朝阳格", "喜忌篇/内十八格", not broken, ["辛日戊子时"], broken, pending,
                            "YH-P-047", "六辛日逢戊子，嫌午未位，运喜西方。"))

    # 13) 正官格：月内有官星（月令本气/藏干透出为正官）；怕冲、忌伤官七杀；喜印身旺财
    month_tg = {shishen.ten_god(dm, h["stem"])["name"] for h in month["hidden"]}
    if "正官" in month_tg:
        broken = []
        if "伤官" in tg_all:
            broken.append("见伤官（含藏口径）" + _star_locations(prof, "伤官"))
        if has_sha:
            broken.append("见七杀（含藏口径）" + _star_locations(prof, "偏官"))
        # 月支被冲
        for a, b in heju.LIUCHONG:
            if ({a, b} <= set(branches)) and (month["branch"] in (a, b)):
                broken.append("月支{}被冲（{}）".format(month["branch"], a + b))
        passing = ["月令藏正官"] + (["喜印"] if "正印" in tg_all or "偏印" in tg_all else [])
        cands.append(_entry("正官格", "内十八格", not broken, passing, broken, [],
                            "YH-P-091", "正官格：月内有官星是也；怕冲，忌见伤官七杀；喜印绶、身旺、财星。"))

    # 14) 杂气：限定月库的具体藏干，透出、冲库与有效开库不可混同。
    store = zhaqi.inspect_storehouse(pillars, heju.LIUCHONG)
    if store is not None and store["范围"] != "无":
        passed = ["{}月生".format(store["月支"])]
        for item in store["月藏候选"]:
            passed.append("月藏{}{}({})：{}".format(
                item["干"], item["十神"], item["气位"],
                "、".join(item["透出柱位"]) + "干透" if item["透出柱位"] else "未透"))
        pairs = store["月库原局冲对"]
        passed.append("月库六冲：" + ("、".join("".join(x["柱位"]) + x["支"] for x in pairs) or "未见"))
        pending = ["透干与开库的关系、刑破害及有效开库欠定",
                   "杀官轻重、身旺、其他格局与岁运须另辨"]
        if store["原局冲对"] and not pairs:
            pending.append("原局另有六冲，但非直接冲月库，不替代月库证据")
        name = "杂气财官格" if store["范围"] == "财官" else "杂气印绶线索"
        entry = _entry(name, "内十八格/论杂气", False, passed, [], pending,
                       "YH-P-091", "杂气财官格：辰戌丑未月生；杀旺官少则要制伏。",
                       "论杂气全文补充及异本出处见 docs/review_r8d.md；仅印另列线索，非新增已证格名。")
        entry["月库证据"] = store
        cands.append(entry)

    # 15) 月上偏官格：月令为偏官（本气/透出七杀）且地支七杀一位；喜身旺、怕冲、喜阳刃
    if "偏官" in month_tg:
        sha_cnt = prof["counts"]["偏官"]["hidden"]  # “用地支”，不再把透干也加一位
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
        cands.append(_entry("月上偏官格", "内十八格", not broken and sha_cnt == 1, passed, broken, pending,
                            "YH-P-091", "月上偏官用地支只要一位，喜身旺、怕冲、喜见阳刃。"))

    # 16) 时杀有“藏在支中”与时干读法。见一位并不能单独证明身旺。
    hour_sha = _star_locations(prof, "偏官", position="时")
    if hour_sha:
        sha_cnt = prof["counts"]["偏官"]["total"]
        pending = ["日主要刚强，尚无足以确认身旺的统一判据"]
        if sha_cnt > 1:
            pending.append("七杀共{}见，透藏同计是否仍算一位待考".format(sha_cnt))
        if not any(h["element"] == dm_e for p in pillars for h in p["hidden"]):
            pending.append("地支未见同类根，尤其不能据一位即判身旺")
        cands.append(_entry("时上一位贵格", "内十八格", False, ["时见七杀：" + hour_sha],
                            [], pending, "YH-P-020 / YH-P-078 / YH-P-091",
                            "时上一位贵，藏在支中是；日主要刚强，名利方有气。"))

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
    broken = [c["格"] for c in cands if c["状态"] == "破格"]
    pending = [c["格"] for c in cands if c["状态"] == "欠定"]
    return {
        "候选": cands,
        "成立": passed,
        "破格": broken,
        "欠定": pending,
        "实际成破": "欠定",
        "note": "成立/破格列表为旧字面检索汇总；原文条件与实际成破分开；一名可多格读法。",
    }
