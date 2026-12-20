# -*- coding: utf-8 -*-
"""R30: 格论层（身弱论 / 弃命从杀论 / 神趣八法 / 格局生死引用）规则层（实验）。

只据固定 A 本《渊海子平》原文（不引他书补义）；逐条回链固定段落，标注证据层级：
原文＝底本字面；推导＝把原文条件操作化为可计算谓词（载体只取透干 + 地支本气）。
不改严格引擎、不改冻结实验层；不进入协议报告。
"""
from yuanhai.engine import relations
from yuanhai.engine import shishen_rules as ss
from yuanhai.engine import xiji_rules as xj

DEAD_BRANCH = {"木": "午", "火": "酉", "土": "亥", "金": "子", "水": "卯"}
DEAD_QUOTES = {"火": "火忌西方酉", "金": "金沉怕水乡", "木": "木神休见午",
               "水": "水到卯中伤", "土": "土宿休行亥"}

RULES = {
    "R-SS-32": {"paragraph_id": "YH-042-P019", "name": "建禄喜财官",
                "quote": "建禄生提月，财官喜透天；不宜身再旺，惟喜茂财源。",
                "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-33": {"paragraph_id": "YH-042-P014", "name": "弃命从杀须会杀",
                "quote": "弃命从杀，须要会杀。", "level": "原文（条件操作化为推导）"},
    "R-SS-34": {"paragraph_id": "YH-041-P009", "name": "壬癸无根火乡贵畏",
                "quote": "阴水无根，火乡有贵。", "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-35": {"paragraph_id": "YH-041-P003", "name": "丙火无根子申全见",
                "quote": "丙火无根，子申全见；无制无生，此身贫贱。",
                "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-36": {"paragraph_id": "YH-041-P004", "name": "六甲坐申三重见子",
                "quote": "六甲坐申，三重见子；运至北方，须防横死。",
                "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-37": {"paragraph_id": "YH-041-P012", "name": "戊寅日主露火成名",
                "quote": "戊寅日主，何愁杀旺；露火成名，水来漂荡。",
                "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-38": {"paragraph_id": "YH-041-P013", "name": "庚午日主支火炎炎",
                "quote": "庚午日主，支火炎炎；见土取贵，见水为嫌。",
                "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-39": {"paragraph_id": "YH-041-P014", "name": "辛金身弱卯提入格",
                "quote": "辛金身弱，卯提入格。", "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-40": {"paragraph_id": "YH-041-P015", "name": "癸酉主衰见财成格",
                "quote": "癸酉主衰，见财成格。", "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-41": {"paragraph_id": "YH-041-P006", "name": "己入亥月怕阴木喜印生",
                "quote": "己入亥月，怕逢阴木；月逢印生，自然成福。",
                "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-42": {"paragraph_id": "YH-041-P007", "name": "己日逢杀印旺财伏",
                "quote": "己日逢杀，印旺财伏；运转东南，贵高财足。",
                "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-43": {"paragraph_id": "YH-041-P008", "name": "壬寅壬戌阳土透露",
                "quote": "壬寅壬戌，阳土透露；不混官星，名崇显禄。",
                "level": "原文诗诀（条件操作化为推导）"},
    "R-SS-44": {"paragraph_id": "YH-046-P002", "name": "印綬见财行财运死绝",
                "quote": "印綬见财，行财运、又兼死绝，必入黄泉；如柱有比肩，庶几有解。",
                "level": "原文（条件操作化为推导）"},
    "R-SS-45": {"paragraph_id": "YH-042-P022", "name": "五行死地诗诀",
                "quote": "火忌西方酉", "level": "原文诗诀（条件操作化为推导）"},
}


def _res(rule_id, status, verdict, detail, checks):
    meta = RULES[rule_id]
    return {"rule_id": rule_id, "name": meta["name"], "paragraph_id": meta["paragraph_id"],
            "quote": meta["quote"], "level": meta["level"], "status": status,
            "verdict": verdict, "detail": detail, "checks": checks}


def _day_gz(chart):
    p = chart["pillars"][2]
    return p["stem"] + p["branch"]


def _rooted(chart, dm):
    me = relations.ELEM_OF_GAN[dm]
    return any(relations.ELEM_OF_GAN[ss._benqi(b)] == me for b in ss._branches(chart))


def _has_full_ju(branches, elem, xj):
    out = []
    for trio, e in xj.SANHE:
        if e == elem and all(b in branches for b in trio):
            out.append("三合" + trio)
    for trio, e in xj.SANHUI:
        if e == elem and all(b in branches for b in trio):
            out.append("三会" + trio)
    return out


def rule_jianlu_xi_caiguan(chart):
    """R-SS-32 建禄喜财官：月支为日干禄位；财官透干为吉，比劫多身再旺为凶。"""
    dm = chart["day_master"]["stem"]
    if chart["pillars"][1]["branch"] != xj.LU[dm]:
        return _res("R-SS-32", "not_applicable", "—",
                    "月支非日干建禄（{}）。".format(xj.LU[dm]), [])
    cai_guan = [p for p in chart["pillars"] if p["position"] != "日"
                and ss._god(dm, p["stem"]) in ("正财", "偏财", "正官", "偏官")]
    bj = ss._bijie_pillars(chart, dm)
    checks = ["月支={}（建禄）".format(xj.LU[dm]),
              "财官透干=" + ("、".join(p["stem"] for p in cai_guan) or "无"),
              "比劫载体柱数={}".format(len(bj))]
    if cai_guan:
        return _res("R-SS-32", "triggered", "吉候选",
                    "建禄格而财官透干，合「建禄生提月，财官喜透天」。", checks)
    if len(bj) >= 2:
        return _res("R-SS-32", "triggered", "凶候选",
                    "建禄格而比劫载体{}柱，合「不宜身再旺」。".format(len(bj)), checks)
    return _res("R-SS-32", "indeterminate", "—", "建禄格而财官不透、比劫不多，喜忌未定。", checks)


def rule_qiming_congsha(chart):
    """R-SS-33 弃命从杀须会杀：日主无根无印无比劫，且官杀会局（全字三合/三会）或官杀载体>=3。"""
    dm = chart["day_master"]["stem"]
    me, guan_elem, yin_elem, cai_elem, shi_elem = ss._elems(dm)
    rooted = _rooted(chart, dm)
    yin = ss._carriers(chart, dm, ("正印", "偏印"))
    bijie_stem = any(p["position"] != "日" and ss._god(dm, p["stem"]) in ("比肩", "劫财")
                     for p in chart["pillars"])
    sha = ss._carriers(chart, dm, ("偏官", "正官"))
    ju = _has_full_ju(ss._branches(chart), guan_elem, xj)
    checks = ["日主本气根=" + str(rooted), "印载体柱数={}".format(len(yin)),
              "比劫透干=" + str(bijie_stem), "官杀载体柱数={}".format(len(sha)),
              "会杀局=" + ("、".join(ju) or "无")]
    if rooted or yin or bijie_stem:
        return _res("R-SS-33", "not_applicable", "—", "日主有根/有印/比劫透，非弃命从杀。", checks)
    if ju or len(sha) >= 3:
        return _res("R-SS-33", "triggered", "从杀格（候选）",
                    "日主无依而官杀会局（或载体{}柱），合「弃命从杀，须要会杀」。".format(len(sha)), checks)
    return _res("R-SS-33", "indeterminate", "—", "日主无依而杀未会局（载体{}柱），从杀条件未备。".format(len(sha)), checks)


def rule_renshui_wugen_huo_luck(chart, dayun=None):
    """R-SS-34 壬癸无根火乡贵畏：壬/癸日主无本气根，大运支本气为火——癸为贵、壬为畏。"""
    dm = chart["day_master"]["stem"]
    if dm not in ("壬", "癸"):
        return _res("R-SS-34", "not_applicable", "—", "日干非壬/癸。", [])
    if _rooted(chart, dm):
        return _res("R-SS-34", "not_applicable", "—", "日主有本气根，非「无根」。", ["本气根=True"])
    checks = ["日干=" + dm, "本气根=False"]
    if not dayun:
        return _res("R-SS-34", "indeterminate", "—", "壬癸无根；需给定大运以判「火乡」。", checks)
    fire = relations.ELEM_OF_GAN[ss._benqi(dayun[1])] == "火"
    checks.append("大运{}支{}本气五行={}".format(dayun, dayun[1], relations.ELEM_OF_GAN[ss._benqi(dayun[1])]))
    if not fire:
        return _res("R-SS-34", "not_triggered", "—", "大运{}非火乡。".format(dayun), checks)
    if dm == "癸":
        return _res("R-SS-34", "triggered", "吉候选", "癸水无根而行火乡，合「阴水无根，火乡有贵」。", checks)
    return _res("R-SS-34", "triggered", "凶候选", "壬水无根而行火乡，合「阳水无根，火乡即畏」。", checks)


def rule_binghuo_wugen_zishen(chart):
    """R-SS-35 丙火无根子申全见：丙日无根、支见子与申、无印（木）无食伤（土）为贫贱候选。"""
    dm = chart["day_master"]["stem"]
    if dm != "丙":
        return _res("R-SS-35", "not_applicable", "—", "日干非丙。", [])
    branches = ss._branches(chart)
    rooted = _rooted(chart, dm)
    yin = ss._carriers(chart, dm, ("正印", "偏印"))
    shi = ss._carriers(chart, dm, ("食神", "伤官"))
    checks = ["本气根=" + str(rooted), "支见子=" + str("子" in branches), "支见申=" + str("申" in branches),
              "印载体柱数={}".format(len(yin)), "食伤载体柱数={}".format(len(shi))]
    if rooted or "子" not in branches or "申" not in branches:
        return _res("R-SS-35", "not_applicable", "—", "不满足「丙火无根、子申全见」。", checks)
    if not yin and not shi:
        return _res("R-SS-35", "triggered", "凶候选",
                    "丙火无根、子申全见而无制无生，合「此身贫贱」。", checks)
    return _res("R-SS-35", "indeterminate", "—", "丙火无根、子申全见，但见印或食伤（有生/有制）。", checks)


def rule_jia_shen_sanchong_zi(chart):
    """R-SS-36 六甲坐申三重见子：日柱甲申、支见三子（>=3）为凶候选；二子欠定。"""
    if _day_gz(chart) != "甲申":
        return _res("R-SS-36", "not_applicable", "—", "日柱非甲申。", [])
    n = ss._branches(chart).count("子")
    checks = ["日柱=甲申", "子支数={}".format(n)]
    if n >= 3:
        return _res("R-SS-36", "triggered", "凶候选",
                    "甲申日而支见{}子，合「六甲坐申，三重见子；运至北方，须防横死」。".format(n), checks)
    if n == 2:
        return _res("R-SS-36", "indeterminate", "—", "甲申日见二子，未及「三重」。", checks)
    return _res("R-SS-36", "not_triggered", "—", "甲申日而子支不足。", checks)


def rule_wuyin_sha_huo_shui(chart):
    """R-SS-37 戊寅日主露火成名水来漂荡：戊寅日、七杀载体>=2，见印（火）为吉，见财（水）为凶。"""
    if _day_gz(chart) != "戊寅":
        return _res("R-SS-37", "not_applicable", "—", "日柱非戊寅。", [])
    dm = chart["day_master"]["stem"]
    sha = ss._carriers(chart, dm, ("偏官",))
    huo = ss._carriers(chart, dm, ("正印", "偏印"))
    shui = ss._carriers(chart, dm, ("正财", "偏财"))
    checks = ["日柱=戊寅", "七杀载体柱数={}".format(len(sha)), "火(印)载体柱数={}".format(len(huo)),
              "水(财)载体柱数={}".format(len(shui))]
    if len(sha) < 2:
        return _res("R-SS-37", "not_triggered", "—", "戊寅日而七杀不旺。", checks)
    if huo:
        return _res("R-SS-37", "triggered", "吉候选", "戊寅日杀旺而露火（印），合「露火成名」。", checks)
    if shui:
        return _res("R-SS-37", "triggered", "凶候选", "戊寅日杀旺而见水（财），合「水来漂荡」。", checks)
    return _res("R-SS-37", "indeterminate", "—", "戊寅日杀旺，未见火亦未见水。", checks)


def rule_gengwu_zhihuo(chart):
    """R-SS-38 庚午日主支火炎炎：庚午日、支见巳午>=2，见土为吉、见水为凶。"""
    if _day_gz(chart) != "庚午":
        return _res("R-SS-38", "not_applicable", "—", "日柱非庚午。", [])
    dm = chart["day_master"]["stem"]
    branches = ss._branches(chart)
    fire_n = sum(1 for b in branches if b in ("巳", "午"))
    tu = ss._carriers(chart, dm, ("正印", "偏印"))  # 庚金印为土
    shui = ss._carriers(chart, dm, ("食神", "伤官"))  # 庚金食伤为水
    checks = ["日柱=庚午", "支火数(巳午)={}".format(fire_n), "土载体柱数={}".format(len(tu)),
              "水载体柱数={}".format(len(shui))]
    if fire_n < 2:
        return _res("R-SS-38", "not_triggered", "—", "庚午日而支火不炎（巳午<2）。", checks)
    if tu:
        return _res("R-SS-38", "triggered", "吉候选", "庚午日支火炎炎而见土，合「见土取贵」。", checks)
    if shui:
        return _res("R-SS-38", "triggered", "凶候选", "庚午日支火炎炎而见水，合「见水为嫌」。", checks)
    return _res("R-SS-38", "indeterminate", "—", "庚午日支火炎炎，未见土亦未见水。", checks)


def rule_xinjin_mao_ti(chart):
    """R-SS-39 辛金身弱卯提入格：辛日卯月且 G17 弱。"""
    dm = chart["day_master"]["stem"]
    month = chart["pillars"][1]["branch"]
    if dm != "辛" or month != "卯":
        return _res("R-SS-39", "not_applicable", "—", "非辛日卯月。", [])
    g17 = ss._g17(chart)
    checks = ["日干=辛", "月支=卯", "G17 旺衰=" + g17]
    if g17 == "弱":
        return _res("R-SS-39", "triggered", "入格候选（诗诀）", "辛金生卯月而身弱，合「辛金身弱，卯提入格」。", checks)
    return _res("R-SS-39", "indeterminate", "—", "辛日卯月而 G17 非弱（{}）。".format(g17), checks)


def rule_guiyou_chengg (chart):
    """R-SS-40 癸酉主衰见财成格：日柱癸酉、G17 弱、见财载体。"""
    if _day_gz(chart) != "癸酉":
        return _res("R-SS-40", "not_applicable", "—", "日柱非癸酉。", [])
    dm = chart["day_master"]["stem"]
    cai = ss._carriers(chart, dm, ("正财", "偏财"))
    g17 = ss._g17(chart)
    checks = ["日柱=癸酉", "G17 旺衰=" + g17, "财载体柱数={}".format(len(cai))]
    if g17 == "弱" and cai:
        return _res("R-SS-40", "triggered", "成格候选（诗诀）", "癸酉日主衰而见财，合「癸酉主衰，见财成格」。", checks)
    return _res("R-SS-40", "indeterminate", "—", "癸酉日而主衰或见财条件未备。", checks)


def rule_ji_hai_yinmu(chart):
    """R-SS-41 己入亥月怕阴木喜印生：己日亥月，乙透为凶，见印（火）为吉。"""
    dm = chart["day_master"]["stem"]
    month = chart["pillars"][1]["branch"]
    if dm != "己" or month != "亥":
        return _res("R-SS-41", "not_applicable", "—", "非己日亥月。", [])
    yi = [p["stem"] for p in chart["pillars"] if p["position"] != "日" and p["stem"] == "乙"]
    yin = ss._carriers(chart, dm, ("正印", "偏印"))
    checks = ["日干=己", "月支=亥", "乙(阴木)透干=" + ("、".join(yi) or "无"),
              "印载体柱数={}".format(len(yin))]
    if yi:
        return _res("R-SS-41", "triggered", "凶候选", "己入亥月而乙木（阴木）透干，合「怕逢阴木」。", checks)
    if yin:
        return _res("R-SS-41", "triggered", "吉候选", "己入亥月而见印（火），合「月逢印生，自然成福」。", checks)
    return _res("R-SS-41", "indeterminate", "—", "己入亥月，未见乙木亦未见印。", checks)


def rule_ji_sha_yinwang_caifu(chart):
    """R-SS-42 己日逢杀印旺财伏：己日、七杀载体>=1、印载体>=2、财载体=0。"""
    dm = chart["day_master"]["stem"]
    if dm != "己":
        return _res("R-SS-42", "not_applicable", "—", "日干非己。", [])
    sha = ss._carriers(chart, dm, ("偏官",))
    yin = ss._carriers(chart, dm, ("正印", "偏印"))
    cai = ss._carriers(chart, dm, ("正财", "偏财"))
    checks = ["七杀载体柱数={}".format(len(sha)), "印载体柱数={}".format(len(yin)),
              "财载体柱数={}".format(len(cai))]
    if not sha:
        return _res("R-SS-42", "not_applicable", "—", "己日而无七杀载体。", checks)
    if len(yin) >= 2 and not cai:
        return _res("R-SS-42", "triggered", "吉候选",
                    "己日逢杀而印旺（{}柱）财伏（无财载体），合「印旺财伏，贵高财足」。".format(len(yin)), checks)
    return _res("R-SS-42", "not_triggered", "—", "己日逢杀而印未旺或财未伏。", checks)


def rule_renyin_renxu_yangtu(chart):
    """R-SS-43 壬寅壬戌阳土透露：日柱壬寅/壬戌，戊透（阳土）且己不透（不混官星）。"""
    if _day_gz(chart) not in ("壬寅", "壬戌"):
        return _res("R-SS-43", "not_applicable", "—", "日柱非壬寅/壬戌。", [])
    stems = [p["stem"] for p in chart["pillars"] if p["position"] != "日"]
    wu = "戊" in stems
    ji = "己" in stems
    checks = ["日柱=" + _day_gz(chart), "戊透=" + str(wu), "己透(官星)=" + str(ji)]
    if wu and not ji:
        return _res("R-SS-43", "triggered", "吉候选",
                    "壬寅/壬戌日而戊土透露、不混己土官星，合「名崇显禄」。", checks)
    return _res("R-SS-43", "not_triggered", "—", "日柱合而戊未透或己混官星。", checks)


def rule_yinjiancai_luck(chart, dayun=None):
    """R-SS-44 印綬见财行财运死绝：印财并见，比肩透为有解；无解而行财运/印死绝为凶候选。"""
    dm = chart["day_master"]["stem"]
    yin = ss._carriers(chart, dm, ("正印", "偏印"))
    cai = ss._carriers(chart, dm, ("正财", "偏财"))
    checks = ["印载体柱数={}".format(len(yin)), "财载体柱数={}".format(len(cai))]
    if not yin or not cai:
        return _res("R-SS-44", "not_applicable", "—", "需印与财并见。", checks)
    bijian = any(p["position"] != "日" and ss._god(dm, p["stem"]) == "比肩" for p in chart["pillars"])
    checks.append("比肩透干=" + str(bijian))
    if bijian:
        return _res("R-SS-44", "triggered", "有解（中性）",
                    "印綬见财而柱有比肩透干，合「如柱有比肩，庶几有解」。", checks)
    if not dayun:
        return _res("R-SS-44", "indeterminate", "—", "印财并见而无比肩；需给定大运以判财运/死绝。", checks)
    cai_luck = ss._luck_hits(dm, dayun, ("正财", "偏财"))
    me, guan_elem, yin_elem, cai_elem, shi_elem = ss._elems(dm)
    yun = ss.CHANGSHENG[yin_elem][dayun[1]]
    checks.append("大运财=" + ("、".join(cai_luck) or "无"))
    checks.append("大运{}支{}，印十二运={}".format(dayun, dayun[1], yun))
    if cai_luck or yun in ("死", "绝"):
        return _res("R-SS-44", "triggered", "凶候选",
                    "印綬见财、无比肩解，而大运{}临财或印死绝，合「行财运、又兼死绝，必入黄泉」。".format(dayun), checks)
    return _res("R-SS-44", "not_triggered", "—", "印财并见无比肩，大运{}非财运亦非印死绝。".format(dayun), checks)


def rule_wuxing_sidi(chart, dayun=None):
    """R-SS-45 五行死地诗诀：火忌酉、金怕子、木怕午、水怕卯、土休亥（原局支或大运支见死位）。"""
    dm = chart["day_master"]["stem"]
    me = relations.ELEM_OF_GAN[dm]
    dead = DEAD_BRANCH[me]
    branches = ss._branches(chart)
    hit_b = [p["position"] for p in chart["pillars"] if p["branch"] == dead]
    hit_l = bool(dayun and dayun[1] == dead)
    checks = ["日主五行=" + me, "死位支=" + dead,
              "原局命中=" + ("、".join(hit_b) or "无"), "大运命中=" + str(hit_l)]
    if hit_b or hit_l:
        where = ("原局" + "、".join(hit_b) + "柱") if hit_b else ""
        if hit_l:
            where = (where + "；" if where else "") + "大运" + dayun
        return _res("R-SS-45", "triggered", "死地提示（诗诀）",
                    "日主{}行{}死位（{}），原文「{}」。".format(me, dead, where, DEAD_QUOTES[me]), checks)
    return _res("R-SS-45", "not_triggered", "—", "原局与大运未见{}死位（{}）。".format(me, dead), checks)


def evaluate_all(chart, dayun=None, year=None, gender="M"):
    """按固定顺序评估 14 条格论层规则。"""
    return [
        rule_jianlu_xi_caiguan(chart),
        rule_qiming_congsha(chart),
        rule_renshui_wugen_huo_luck(chart, dayun=dayun),
        rule_binghuo_wugen_zishen(chart),
        rule_jia_shen_sanchong_zi(chart),
        rule_wuyin_sha_huo_shui(chart),
        rule_gengwu_zhihuo(chart),
        rule_xinjin_mao_ti(chart),
        rule_guiyou_chengg(chart),
        rule_ji_hai_yinmu(chart),
        rule_ji_sha_yinwang_caifu(chart),
        rule_renyin_renxu_yangtu(chart),
        rule_yinjiancai_luck(chart, dayun=dayun),
        rule_wuxing_sidi(chart, dayun=dayun),
    ]
